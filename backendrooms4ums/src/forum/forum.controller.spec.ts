import {
  BadRequestException,
  InternalServerErrorException,
} from '@nestjs/common';
import { CommentsService } from './comments.service';
import { ForumController, isAllowedAttachment } from './forum.controller';
import { PostsService } from './posts.service';
import { StorageService } from '../storage/storage.service';

describe('ForumController post attachments', () => {
  let controller: ForumController;
  let postsService: jest.Mocked<Partial<PostsService>>;
  let storageService: jest.Mocked<Partial<StorageService>>;

  const image = {
    originalname: 'foto.png',
    mimetype: 'image/png',
    buffer: Buffer.from('image bytes'),
    size: 11,
  } as Express.Multer.File;
  const document = {
    originalname: 'reporte.pdf',
    mimetype: 'application/pdf',
    buffer: Buffer.from('%PDF-1.7'),
    size: 8,
  } as Express.Multer.File;

  beforeEach(() => {
    storageService = {
      uploadFile: jest.fn().mockResolvedValue(undefined),
      getAttachmentUrl: jest.fn(async (path: string) => `https://signed.test/${path}`),
      deleteFiles: jest.fn().mockResolvedValue(undefined),
    };
    postsService = {
      findByIdempotencyKey: jest.fn().mockResolvedValue(null),
      create: jest.fn().mockImplementation(async (post) => ({
        toObject: () => ({ _id: 'post-1', ...post }),
      })),
      signAttachments: jest.fn(async (post: any) => ({
        ...post,
        attachments: await Promise.all(
          post.attachments.map(async (attachment: any) => ({
            ...attachment,
            url: await storageService.getAttachmentUrl!(attachment.path),
          })),
        ),
      })),
    };
    controller = new ForumController(
      postsService as PostsService,
      {} as CommentsService,
      storageService as StorageService,
      jest.fn() as any,
    );
  });

  it('accepts supported image and document types only when MIME matches', () => {
    expect(isAllowedAttachment(image)).toBe(true);
    expect(isAllowedAttachment(document)).toBe(true);
    expect(isAllowedAttachment({
      originalname: 'script.pdf',
      mimetype: 'application/javascript',
    })).toBe(false);
    expect(isAllowedAttachment({
      originalname: 'archive.zip',
      mimetype: 'application/zip',
    })).toBe(false);
  });

  it('rejects empty or oversized files before contacting Storage', async () => {
    const emptyFile = { ...image, size: 0 };
    const oversizedFile = { ...image, size: 3 * 1024 * 1024 + 1 };

    for (const file of [emptyFile, oversizedFile]) {
      await expect(
        controller.createPost(
          { user: { userId: 'user-1', username: 'Tester' } },
          { title: 'Reporte', content: 'Adjunto evidencia', roomId: 'general' },
          [file as Express.Multer.File],
          'post-key',
        ),
      ).rejects.toThrow(BadRequestException);
    }

    expect(storageService.uploadFile).not.toHaveBeenCalled();
  });

  it('uploads photos and documents to Storage before creating the post', async () => {
    const result = await controller.createPost(
      { user: { userId: 'user-1', username: 'Tester' } },
      { title: 'Reporte', content: 'Adjunto evidencia', roomId: 'general' },
      [image, document],
      'post-key',
    );

    expect(storageService.uploadFile).toHaveBeenCalledTimes(2);
    expect(postsService.create).toHaveBeenCalledWith(
      expect.objectContaining({
        title: 'Reporte',
        authorId: 'user-1',
        attachments: [
          expect.objectContaining({
            path: expect.stringMatching(/^forum\//),
            type: 'image/png',
            name: 'foto.png',
          }),
          expect.objectContaining({
            path: expect.stringMatching(/^forum\//),
            type: 'application/pdf',
            name: 'reporte.pdf',
          }),
        ],
      }),
    );
    expect(postsService.create?.mock.calls[0][0].attachments[0]).not.toHaveProperty('url');
    expect(result.attachments[0].url).toMatch(/^https:\/\/signed\.test\/forum\//);
    expect(storageService.getAttachmentUrl).toHaveBeenCalledTimes(2);
  });

  it('does not save a post if any attachment upload fails and cleans prior uploads', async () => {
    storageService.uploadFile
      ?.mockResolvedValueOnce(undefined)
      .mockRejectedValueOnce(new Error('Supabase upload failed'));

    await expect(
      controller.createPost(
        { user: { userId: 'user-1', username: 'Tester' } },
        { title: 'Reporte', content: 'Adjunto evidencia', roomId: 'general' },
        [image, document],
        'post-key',
      ),
    ).rejects.toThrow(BadRequestException);

    expect(storageService.deleteFiles).toHaveBeenCalledWith(
      expect.arrayContaining([expect.stringMatching(/^forum\//)]),
    );
    expect(postsService.create).not.toHaveBeenCalled();
  });

  it('cleans uploaded files if database persistence fails', async () => {
    postsService.create?.mockRejectedValue(new Error('database unavailable'));

    await expect(
      controller.createPost(
        { user: { userId: 'user-1', username: 'Tester' } },
        { title: 'Reporte', content: 'Adjunto evidencia', roomId: 'general' },
        [image],
        'post-key',
      ),
    ).rejects.toThrow(InternalServerErrorException);

    expect(storageService.deleteFiles).toHaveBeenCalledWith([
      expect.stringMatching(/^forum\//),
    ]);
  });
});
