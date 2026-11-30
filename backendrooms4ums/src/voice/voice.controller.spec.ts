import { ServiceUnavailableException } from '@nestjs/common';
import { ConfigService } from '@nestjs/config';
import { Test } from '@nestjs/testing';
import { VoiceController } from './voice.controller';

describe('VoiceController', () => {
  let controller: VoiceController;
  let environment: Record<string, string | undefined>;

  beforeEach(async () => {
    environment = {};
    const moduleRef = await Test.createTestingModule({
      controllers: [VoiceController],
      providers: [
        {
          provide: ConfigService,
          useValue: { get: (name: string) => environment[name] },
        },
      ],
    }).compile();
    controller = moduleRef.get(VoiceController);
  });

  it('returns STUN servers and marks TURN as unconfigured', () => {
    expect(controller.getIceServers()).toEqual({
      iceServers: [
        { urls: 'stun:stun.l.google.com:19302' },
        { urls: 'stun:stun1.l.google.com:19302' },
      ],
      turnConfigured: false,
    });
  });

  it('includes TURN credentials from the server environment', () => {
    environment = {
      TURN_URLS: 'turn:relay.example:3478,turns:relay.example:5349',
      TURN_USERNAME: 'relay-user',
      TURN_CREDENTIAL: 'relay-secret',
    };

    expect(controller.getIceServers()).toMatchObject({
      iceServers: [
        {},
        {},
        {
          urls: ['turn:relay.example:3478', 'turns:relay.example:5349'],
          username: 'relay-user',
          credential: 'relay-secret',
        },
      ],
      turnConfigured: true,
    });
  });

  it('rejects partial TURN configuration', () => {
    environment = { TURN_URLS: 'turn:relay.example:3478' };

    expect(() => controller.getIceServers()).toThrow(
      ServiceUnavailableException,
    );
  });
});
