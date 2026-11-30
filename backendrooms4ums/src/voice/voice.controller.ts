import {
  Controller,
  Get,
  ServiceUnavailableException,
  UseGuards,
} from '@nestjs/common';
import { ConfigService } from '@nestjs/config';
import { AuthGuard } from '@nestjs/passport';

interface IceServerConfig {
  urls: string | string[];
  username?: string;
  credential?: string;
}

const STUN_SERVERS: IceServerConfig[] = [
  { urls: 'stun:stun.l.google.com:19302' },
  { urls: 'stun:stun1.l.google.com:19302' },
];

@Controller('voice')
@UseGuards(AuthGuard('jwt'))
export class VoiceController {
  constructor(private readonly configService: ConfigService) {}

  @Get('ice-servers')
  getIceServers() {
    const rawUrls = this.configService.get<string>('TURN_URLS')?.trim() ?? '';
    const username = this.configService.get<string>('TURN_USERNAME')?.trim() ?? '';
    const credential = this.configService.get<string>('TURN_CREDENTIAL') ?? '';
    const suppliedFields = [rawUrls, username, credential].filter(Boolean).length;

    if (suppliedFields > 0 && suppliedFields < 3) {
      throw new ServiceUnavailableException(
        'La configuración TURN está incompleta en el servidor.',
      );
    }

    const iceServers: IceServerConfig[] = [...STUN_SERVERS];
    if (suppliedFields === 3) {
      const urls = rawUrls.split(',').map((url) => url.trim()).filter(Boolean);
      if (urls.length === 0 || urls.some((url) => !/^turns?:/i.test(url))) {
        throw new ServiceUnavailableException(
          'TURN_URLS debe contener URLs turn: o turns: válidas.',
        );
      }
      iceServers.push({ urls, username, credential });
    }

    return {
      iceServers,
      turnConfigured: suppliedFields === 3,
    };
  }
}
