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
    postsService = {
      findByIdempotencyKey: jest.fn().mockResolvedValue(null),
      create: jest.fn().mockResolvedValue({ _id: 'post-1' }),
    };
    storageService = {
      uploadFile: jest.fn().mockResolvedValue(undefined),
      getAttachmentUrl: jest.fn(async (path: string) => `https://signed.test/${path}`),
      deleteFiles: jest.fn().mockResolvedValue(undefined),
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
    await controller.createPost(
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
          expect.objectContaining({ type: 'image/png', name: 'foto.png' }),
          expect.objectContaining({ type: 'application/pdf', name: 'reporte.pdf' }),
        ],
      }),
    );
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
