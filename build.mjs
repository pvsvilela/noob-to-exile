// Apenas os arquivos usados pelo navegador ficam públicos.
import { copyFile, mkdir } from 'node:fs/promises';

await mkdir('public', { recursive: true });
for (const name of ['index.html', 'emblema.svg', 'noob-to-exile.svg']) {
  await copyFile(name, 'public/' + name);
}
