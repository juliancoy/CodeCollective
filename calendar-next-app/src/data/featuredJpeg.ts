import { FEATURE_TITLE } from './feature';
import { formatShortDay, formatTime } from './time';
import type { CalEvent } from './types';

const WIDTH = 1080;
const HEADER_HEIGHT = 360;
const ROW_HEIGHT = 330;
const FOOTER_HEIGHT = 190;
const PAD = 64;
const GOLD = '#f2b233';
const NAVY = '#002a61';
const CREAM = '#fff9ec';

function loadImage(src: string): Promise<HTMLImageElement> {
  return new Promise((resolve, reject) => {
    const image = new Image();
    image.crossOrigin = 'anonymous';
    image.onload = () => resolve(image);
    image.onerror = () => reject(new Error(`Could not load ${src}`));
    image.src = src;
  });
}

function cover(
  context: CanvasRenderingContext2D,
  image: CanvasImageSource,
  sourceWidth: number,
  sourceHeight: number,
  x: number,
  y: number,
  width: number,
  height: number,
) {
  const scale = Math.max(width / sourceWidth, height / sourceHeight);
  const sw = width / scale;
  const sh = height / scale;
  const sx = (sourceWidth - sw) / 2;
  const sy = (sourceHeight - sh) / 2;
  context.drawImage(image, sx, sy, sw, sh, x, y, width, height);
}

function linesFor(context: CanvasRenderingContext2D, text: string, width: number): string[] {
  const lines: string[] = [];
  let line = '';
  for (const word of text.split(/\s+/)) {
    const candidate = line ? `${line} ${word}` : word;
    if (context.measureText(candidate).width <= width) {
      line = candidate;
    } else {
      if (line) lines.push(line);
      line = word;
    }
  }
  if (line) lines.push(line);
  return lines;
}

function textBlock(
  context: CanvasRenderingContext2D,
  text: string,
  x: number,
  y: number,
  width: number,
  lineHeight: number,
  maxLines: number,
) {
  const lines = linesFor(context, text, width).slice(0, maxLines);
  lines.forEach((line, index) => {
    const last = index === lines.length - 1 && lines.length === maxLines;
    context.fillText(last && line.length < text.length ? `${line.replace(/[,.]?$/, '')}…` : line, x, y + index * lineHeight);
  });
}

function downloadBlob(blob: Blob) {
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = 'baltimore-christmas-week-code-collective.jpg';
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1_000);
}

export async function downloadFeaturedJpeg(events: readonly CalEvent[], tz: string): Promise<void> {
  const height = HEADER_HEIGHT + events.length * ROW_HEIGHT + FOOTER_HEIGHT;
  const canvas = document.createElement('canvas');
  canvas.width = WIDTH;
  canvas.height = height;
  const context = canvas.getContext('2d');
  if (!context) throw new Error('Canvas is unavailable');

  context.fillStyle = CREAM;
  context.fillRect(0, 0, WIDTH, height);
  context.fillStyle = NAVY;
  context.fillRect(0, 0, WIDTH, HEADER_HEIGHT);

  try {
    const banner = await loadImage('/images/namebanner_wide.png');
    const bannerWidth = WIDTH - PAD * 2;
    const bannerHeight = bannerWidth * (banner.naturalHeight / banner.naturalWidth);
    context.drawImage(banner, PAD, 42, bannerWidth, bannerHeight);
  } catch {
    context.fillStyle = '#ffffff';
    context.font = '700 62px Instrument Sans, Arial, sans-serif';
    context.fillText('CODE COLLECTIVE', PAD, 130);
  }

  context.fillStyle = GOLD;
  context.font = '700 56px Instrument Sans, Arial, sans-serif';
  context.fillText(FEATURE_TITLE, PAD, HEADER_HEIGHT - 58);

  const images = await Promise.all(
    events.map(async (event) => {
      if (!event.image) return null;
      try {
        return await loadImage(event.image);
      } catch {
        return null;
      }
    }),
  );

  events.forEach((event, index) => {
    const top = HEADER_HEIGHT + index * ROW_HEIGHT + 20;
    const imageX = PAD;
    const imageY = top + 24;
    const imageWidth = 300;
    const imageHeight = 250;

    context.fillStyle = GOLD;
    context.fillRect(PAD - 20, top, WIDTH - PAD * 2 + 40, ROW_HEIGHT - 20);

    const image = images[index];
    if (image) {
      cover(context, image, image.naturalWidth, image.naturalHeight, imageX, imageY, imageWidth, imageHeight);
    } else {
      context.fillStyle = NAVY;
      context.fillRect(imageX, imageY, imageWidth, imageHeight);
      context.fillStyle = GOLD;
      context.font = '700 82px Instrument Sans, Arial, sans-serif';
      context.textAlign = 'center';
      context.fillText(event.initials, imageX + imageWidth / 2, imageY + 150);
      context.textAlign = 'left';
    }

    const textX = imageX + imageWidth + 36;
    const textWidth = WIDTH - PAD - textX;
    context.fillStyle = NAVY;
    context.font = '700 23px Instrument Sans, Arial, sans-serif';
    context.fillText('FEATURED', textX, imageY + 22);
    context.font = '600 25px Instrument Sans, Arial, sans-serif';
    const when = `${formatShortDay(event.dayKey, tz)}${event.allDay ? '' : ` · ${formatTime(event.start, tz)}`}`;
    context.fillText(when, textX, imageY + 60);
    context.font = '700 36px Instrument Sans, Arial, sans-serif';
    textBlock(context, event.title, textX, imageY + 108, textWidth, 42, 2);
    context.font = '400 23px Instrument Sans, Arial, sans-serif';
    textBlock(
      context,
      event.excerpt || `${event.orgName} presents this Baltimore community event.`,
      textX,
      imageY + 202,
      textWidth,
      29,
      3,
    );
  });

  const footerTop = HEADER_HEIGHT + events.length * ROW_HEIGHT;
  context.fillStyle = NAVY;
  context.fillRect(0, footerTop, WIDTH, FOOTER_HEIGHT);
  context.fillStyle = '#ffffff';
  context.font = '600 34px Instrument Sans, Arial, sans-serif';
  context.textAlign = 'center';
  context.fillText('Brought to you by Code Collective', WIDTH / 2, footerTop + 82);
  context.fillStyle = GOLD;
  context.font = '500 25px Instrument Sans, Arial, sans-serif';
  context.fillText('codecollective.us', WIDTH / 2, footerTop + 130);
  context.textAlign = 'left';

  const blob = await new Promise<Blob>((resolve, reject) => {
    canvas.toBlob(
      (result) => (result ? resolve(result) : reject(new Error('JPEG export failed'))),
      'image/jpeg',
      0.92,
    );
  });
  downloadBlob(blob);
}
