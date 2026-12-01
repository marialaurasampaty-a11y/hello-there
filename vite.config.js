import { defineConfig } from 'vite';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

// Embed the original hero screenshot during the HTML transform, avoiding
// a separate request for a public asset with spaces in its file name.
const heroFile = 'WhatsApp Image 2026-11-26 at 21.47.39.jpeg';
const heroPath = '/app-media/' + encodeURIComponent(heroFile);
export default defineConfig({
  plugins: [{
    name: 'inline-original-app-screenshot',
    transformIndexHtml: {
      order: 'pre',
      handler(html) {
        const bytes = readFileSync(fileURLToPath(new URL('./public/app-media/' + heroFile, import.meta.url)));
        const inline = 'data:image/jpeg;base64,' + bytes.toString('base64');
        return html.replaceAll('src="' + heroPath + '"', 'src="' + inline + '"');
      }
    }
  }]
});
