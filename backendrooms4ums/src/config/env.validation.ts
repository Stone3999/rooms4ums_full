import * as Joi from 'joi';

export const envValidationSchema = Joi.object({
  PORT: Joi.number().default(3000),
  
  // Supabase (PostgreSQL)
  SUPABASE_URL: Joi.string().required(),
  SUPABASE_KEY: Joi.string().required(),
  DATABASE_URL: Joi.string().required(),
  DIRECT_URL: Joi.string().required(),

  // MongoDB Atlas
  MONGO_URI: Joi.string().required(),

  // Redis
  REDIS_HOST: Joi.string().required(),
  REDIS_PORT: Joi.number().default(6379),
  REDIS_PASSWORD: Joi.string().allow('').default(''),

  // Object Storage
  // SUPABASE_KEY suele ser la clave publica (anon/publishable) y NO puede
  // escribir en Storage. Para subir archivos se necesita la service_role.
  // Si no se define, se usa SUPABASE_KEY y el upload fallara con RLS.
  SUPABASE_SERVICE_ROLE_KEY: Joi.string().allow('').optional(),
  SUPABASE_BUCKET_NAME: Joi.string().default('uploads'),

  // Firebase Cloud Messaging (push remoto).
  // Ambos son opcionales: si faltan, el backend arranca igual y el push
  // remoto simplemente queda deshabilitado (el push local sigue funcionando).
  // En Render conviene usar FIREBASE_SERVICE_ACCOUNT_JSON porque no hay
  // sistema de archivos persistente.
  FIREBASE_SERVICE_ACCOUNT_PATH: Joi.string().allow('').optional(),
  FIREBASE_SERVICE_ACCOUNT_JSON: Joi.string().allow('').optional(),

  // TURN credentials are configured server-side and served only to authenticated clients.
  TURN_URLS: Joi.string().allow('').optional(),
  TURN_USERNAME: Joi.string().allow('').optional(),
  TURN_CREDENTIAL: Joi.string().allow('').optional(),
});
