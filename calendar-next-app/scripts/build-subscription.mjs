import { rolldown } from 'rolldown';

const bundle = await rolldown({
  input: 'src/data/subscription.ts',
  platform: 'neutral',
});
try {
  await bundle.write({ file: '../.docker-local/calendar-subscription.mjs', format: 'es' });
} finally {
  await bundle.close();
}
