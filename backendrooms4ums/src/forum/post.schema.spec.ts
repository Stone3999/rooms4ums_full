import { Mongoose } from 'mongoose';
import { PostSchema } from './post.schema';

describe('PostSchema attachments', () => {
  it('casts image and document attachment objects as subdocuments', () => {
    const mongoose = new Mongoose();
    const PostModel = mongoose.model('PostAttachmentTest', PostSchema);
    const post = new PostModel({
      title: 'Reporte',
      content: 'Adjunto evidencia',
      authorId: 'user-1',
      authorName: 'Tester',
      roomId: 'general',
      attachments: [
        {
          path: 'forum/photo.png',
          type: 'image/png',
          name: 'photo.png',
        },
        {
          path: 'forum/report.pdf',
          type: 'application/pdf',
          name: 'report.pdf',
        },
      ],
    });

    expect(post.validateSync()).toBeUndefined();
    expect(post.attachments).toHaveLength(2);
    expect(post.attachments[0].type).toBe('image/png');
    expect(post.attachments[1].type).toBe('application/pdf');
  });
});
