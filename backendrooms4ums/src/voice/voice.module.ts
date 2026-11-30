import { Module } from '@nestjs/common';
import { AuthModule } from '../auth/auth.module';
import { VoiceController } from './voice.controller';
import { VoiceGateway } from './voice.gateway';

@Module({
  imports: [AuthModule],
  controllers: [VoiceController],
  providers: [VoiceGateway],
})
export class VoiceModule {}
