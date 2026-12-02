import { defineConfig } from 'vite';
import { fileURLToPath } from 'node:url';
import { createHash } from 'node:crypto';
import sharp from 'sharp';

const sources = [
  ['WhatsApp Image 2026-11-26 at 21.47.39.jpeg', 'app-inicio', 600, 82],
  ['WhatsApp Image 2026-11-26 at 21.47.47.jpeg', 'app-quiz', 540, 82],
  ['WhatsApp Image 2026-11-26 at 21.47.58.jpeg', 'app-ebook', 540, 82],
  ['WhatsApp Image 2026-11-26 at 21.48.09.jpeg', 'app-receitas', 540, 82],
  ['imagem ceia.png', 'ceia', 800, 80],
  ['imagem video aulas.png', 'videoaulas', 800, 80],
  ['imagem podcast.png', 'podcasts', 800, 80]
];

export default defineConfig(({ command }) => {
  const production = command === 'build';
  let prepared;
  function prepare() {
    if (!prepared) prepared = Promise.all(sources.map(async ([file, name, width, quality]) => {
      const input = fileURLToPath(new URL('./public/app-media/' + encodeURIComponent(file), import.meta.url));
      const { data, info } = await sharp(input).rotate().resize({ width, withoutEnlargement: true }).webp({ quality }).toBuffer({ resolveWithObject: true });
      const hash = createHash('sha256').update(data).digest('hex').slice(0, 12);
      const jpeg = name === 'app-inicio' ? await sharp(data).jpeg({ quality: 85 }).toBuffer() : null;
      return { jpeg, original: '/app-media/' + encodeURIComponent(file), output: 'assets/' + name + '-' + hash + '.webp', data, width: info.width, height: info.height };
    }));
    return prepared;
  }
  return {
    plugins: [{
      name: 'optimized-christmas-media',
      async buildStart() {
        if (!production) return;
        for (const asset of await prepare()) this.emitFile({ type: 'asset', fileName: asset.output, source: asset.data });
      },
      transformIndexHtml: {
        order: 'post',
        async handler(html) {
          for (const asset of await prepare()) {
            const url = production ? '/' + asset.output : 'data:image/webp;base64,' + asset.data.toString('base64');
            html = html.replace(/<img\b[^>]*>/g, tag => {
              if (!tag.includes('src="' + asset.original + '"')) return tag;
              // The first-fold screenshot must work even if the CDN misses an emitted asset.
              // Inline only this compressed image, leaving all other images cacheable.
              const hero = asset.original.includes('21.47.39.jpeg') && !tag.includes('loading="lazy"');
              const source = hero ? 'data:image/jpeg;base64,' + asset.jpeg.toString('base64') : url;
              return tag.replace('src="' + asset.original + '"', 'src="' + source + '" width="' + asset.width + '" height="' + asset.height + '"');
            });
            html = html.replaceAll('poster="' + asset.original + '"', 'poster="' + url + '"');
            if (production) html = html.replaceAll('href="' + asset.original + '"', 'href="' + url + '"');
          }
          return html;
        }
      }
    }]
  };
});
