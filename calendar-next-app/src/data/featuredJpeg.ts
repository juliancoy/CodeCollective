import { FEATURE_TITLE } from './feature';
import { formatShortDay, formatTime } from './time';
import type { CalEvent } from './types';

const WIDTH = 1080;
const HEADER_HEIGHT = 300;
const ROW_HEIGHT = 290;
const FOOTER_HEIGHT = 240;
const PAD = 54;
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
  context.save();
  context.beginPath();
  context.roundRect(x, y, width, height, 16);
  context.clip();
  context.drawImage(image, sx, sy, sw, sh, x, y, width, height);
  context.restore();
}

function snowflake(context: CanvasRenderingContext2D, x: number, y: number, radius: number) {
  context.save();
  context.translate(x, y);
  context.strokeStyle = '#ffffff';
  context.globalAlpha = 0.72;
  context.lineWidth = 3;
  context.lineCap = 'round';
  for (let turn = 0; turn < 3; turn += 1) {
    context.rotate(Math.PI / 3);
    context.beginPath();
    context.moveTo(-radius, 0);
    context.lineTo(radius, 0);
    context.moveTo(radius * 0.58, 0);
    context.lineTo(radius * 0.78, -radius * 0.2);
    context.moveTo(radius * 0.58, 0);
    context.lineTo(radius * 0.78, radius * 0.2);
    context.moveTo(-radius * 0.58, 0);
    context.lineTo(-radius * 0.78, -radius * 0.2);
    context.moveTo(-radius * 0.58, 0);
    context.lineTo(-radius * 0.78, radius * 0.2);
    context.stroke();
  }
  context.restore();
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
  link.download = 'baltimore-holiday-week-code-collective.jpg';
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

  let banner: HTMLImageElement | null = null;
  try {
    banner = await loadImage('/images/namebanner_wide.png');
    const bannerWidth = 570;
    const bannerHeight = bannerWidth * (banner.naturalHeight / banner.naturalWidth);
    context.drawImage(banner, PAD, 34, bannerWidth, bannerHeight);
  } catch {
    context.fillStyle = '#ffffff';
    context.font = '700 54px Instrument Sans, Arial, sans-serif';
    context.fillText('CODE COLLECTIVE', PAD, 110);
  }

  snowflake(context, 824, 78, 34);
  snowflake(context, 962, 166, 23);
  snowflake(context, 738, 194, 15);
  context.fillStyle = GOLD;
  context.font = '700 48px Instrument Sans, Arial, sans-serif';
  context.fillText(FEATURE_TITLE, PAD, HEADER_HEIGHT - 38);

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
    const top = HEADER_HEIGHT + index * ROW_HEIGHT + 18;
    const imageX = PAD;
    const imageY = top + 22;
    const imageWidth = 276;
    const imageHeight = 214;

    context.fillStyle = '#ffffff';
    context.beginPath();
    context.roundRect(PAD - 18, top, WIDTH - PAD * 2 + 36, ROW_HEIGHT - 26, 20);
    context.fill();
    context.fillStyle = GOLD;
    context.beginPath();
    context.roundRect(PAD - 18, top, 9, ROW_HEIGHT - 26, [20, 0, 0, 20]);
    context.fill();

    const image = images[index];
    if (image) {
      cover(context, image, image.naturalWidth, image.naturalHeight, imageX, imageY, imageWidth, imageHeight);
    } else {
      context.fillStyle = NAVY;
      context.beginPath();
      context.roundRect(imageX, imageY, imageWidth, imageHeight, 16);
      context.fill();
      context.fillStyle = GOLD;
      context.font = '700 82px Instrument Sans, Arial, sans-serif';
      context.textAlign = 'center';
      context.fillText(event.initials, imageX + imageWidth / 2, imageY + 132);
      context.textAlign = 'left';
    }

    const textX = imageX + imageWidth + 34;
    const textWidth = WIDTH - PAD - textX;
    context.fillStyle = NAVY;
    context.font = '600 25px Instrument Sans, Arial, sans-serif';
    const when = `${formatShortDay(event.dayKey, tz)}${event.allDay ? '' : ` · ${formatTime(event.start, tz)}`}`;
    context.fillText(when, textX, imageY + 28);
    context.font = '700 34px Instrument Sans, Arial, sans-serif';
    textBlock(context, event.title, textX, imageY + 74, textWidth, 39, 2);
    context.font = '400 22px Instrument Sans, Arial, sans-serif';
    textBlock(
      context,
      event.excerpt || `${event.orgName} presents this Baltimore community event.`,
      textX,
      imageY + 168,
      textWidth,
      28,
      2,
    );
  });

  const footerTop = HEADER_HEIGHT + events.length * ROW_HEIGHT;
  context.fillStyle = NAVY;
  context.fillRect(0, footerTop, WIDTH, FOOTER_HEIGHT);
  if (banner) {
    const bannerWidth = 360;
    const bannerHeight = bannerWidth * (banner.naturalHeight / banner.naturalWidth);
    context.drawImage(banner, (WIDTH - bannerWidth) / 2, footerTop + 20, bannerWidth, bannerHeight);
  }
  context.fillStyle = '#ffffff';
  context.font = '600 30px Instrument Sans, Arial, sans-serif';
  context.textAlign = 'center';
  context.fillText('Brought to you by Code Collective', WIDTH / 2, footerTop + 158);
  context.fillStyle = GOLD;
  context.font = '500 23px Instrument Sans, Arial, sans-serif';
  context.fillText('codecollective.us', WIDTH / 2, footerTop + 202);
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
