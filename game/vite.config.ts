import { defineConfig, type Plugin } from 'vite';
import fs from 'node:fs';
import path from 'node:path';

/** De creatures, achtergrond en baas-intro staan in de hoofdmap en worden hier gebruikt zonder kopie in Git. */
const HOOFD = path.resolve(import.meta.dirname, '..');
const DEEL = [/^px\/\w+\.png$/, /^bg\/0\.webp$/, /^intro\/knopbeer\.mp4$/];
const TYPE: Record<string, string> = { png: 'image/png', webp: 'image/webp', mp4: 'video/mp4' };
const gedeeld = (): Plugin => ({
  name: 'gedeelde-beelden',
  configureServer(server) {
    server.middlewares.use((req, res, next) => {
      const naam = decodeURIComponent((req.url ?? '').split('?')[0]!).slice(1);
      if (!DEEL.some((r) => r.test(naam))) return next();
      const f = path.join(HOOFD, naam);
      if (!fs.existsSync(f)) return next();
      res.setHeader('content-type', TYPE[naam.split('.').pop()!]!);
      fs.createReadStream(f).pipe(res);
    });
  },
  generateBundle() {
    for (const map of ['px', 'bg', 'intro']) for (const f of fs.readdirSync(path.join(HOOFD, map))) {
      const naam = `${map}/${f}`;
      if (DEEL.some((r) => r.test(naam))) this.emitFile({ type: 'asset', fileName: naam, source: fs.readFileSync(path.join(HOOFD, naam)) });
    }
  },
});
export default defineConfig({ base: './', plugins: [gedeeld()], build: { target: 'es2022', chunkSizeWarningLimit: 900 } });
