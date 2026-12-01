import { defineConfig } from 'vite';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

// Embed the four app screenshots, including the video poster, to avoid
// production hosting issues with URL-encoded file names.
const screenshots = [
  'WhatsApp Image 2026-11-26 at 21.47.39.jpeg',
  'WhatsApp Image 2026-11-26 at 21.47.47.jpeg',
  'WhatsApp Image 2026-11-26 at 21.47.58.jpeg',
  'WhatsApp Image 2026-11-26 at 21.48.09.jpeg'
];
export default defineConfig({
  plugins: [{
    name: 'inline-app-screenshots',
    transformIndexHtml: {
      order: 'pre',
      handler(html) {
        for (const file of screenshots) {
          const path = '/app-media/' + encodeURIComponent(file);
          const bytes = readFileSync(fileURLToPath(new URL('./public/app-media/' + file, import.meta.url)));
          const inline = 'data:image/jpeg;base64,' + bytes.toString('base64');
          for (const attr of ['src', 'poster']) {
            html = html.replaceAll(attr + '="' + path + '"', attr + '="' + inline + '"');
          }
        }
        return html;
      }
    }
  }]
});
