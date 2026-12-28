import { assetUrl, type Card } from "@/lib/api";
import type { Lang } from "@/lib/i18n";

function wrap(ctx: CanvasRenderingContext2D, text: string, maxWidth: number) {
  const words = text.split(/\s+/);
  const lines: string[] = [];
  let current = "";
  for (const word of words) {
    const next = current ? `${current} ${word}` : word;
    if (ctx.measureText(next).width <= maxWidth) current = next;
    else {
      if (current) lines.push(current);
      current = word;
    }
  }
  if (current) lines.push(current);
  return lines;
}

function loadImage(src: string) {
  return new Promise<HTMLImageElement>((resolve, reject) => {
    const image = new Image();
    image.onload = () => resolve(image);
    image.onerror = () => reject(new Error("image"));
    image.src = src;
  });
}

export async function renderWisdomCard(card: Card, lang: Lang) {
  const canvas = document.createElement("canvas");
  canvas.width = 1080;
  canvas.height = 1280;
  const ctx = canvas.getContext("2d");
  if (!ctx) throw new Error("canvas");

  ctx.fillStyle = "#F6F3EA";
  ctx.fillRect(0, 0, canvas.width, canvas.height);
  ctx.fillStyle = "#183B30";
  ctx.fillRect(0, 0, canvas.width, 120);
  ctx.fillStyle = "#D4AF64";
  ctx.font = "600 28px 'Noto Sans', sans-serif";
  ctx.fillText("WORLD WISDOM", 64, 74);

  const image = await loadImage(assetUrl(card.visual_asset_url || card.background_image));
  const imageHeight = 620;
  const scale = Math.max(canvas.width / image.width, imageHeight / image.height);
  const drawWidth = image.width * scale;
  const drawHeight = image.height * scale;
  ctx.save();
  ctx.beginPath();
  ctx.rect(0, 120, canvas.width, imageHeight);
  ctx.clip();
  ctx.drawImage(image, (canvas.width - drawWidth) / 2, 120 + (imageHeight - drawHeight) / 2, drawWidth, drawHeight);
  ctx.restore();

  ctx.fillStyle = "#183B30";
  ctx.font = "700 54px 'Noto Serif', serif";
  const headline = card.headline || card.stable_ref;
  let y = 800;
  for (const line of wrap(ctx, headline, 952).slice(0, 3)) {
    ctx.fillText(line, 64, y);
    y += 64;
  }

  ctx.fillStyle = "#1C2420";
  ctx.font = "400 32px 'Noto Sans', sans-serif";
  const meaning = card.simple_meaning?.body || card.original_text;
  for (const line of wrap(ctx, meaning, 952).slice(0, 4)) {
    ctx.fillText(line, 64, y + 12);
    y += 44;
  }

  if (card.practical_takeaway) {
    ctx.fillStyle = "#3F6B56";
    ctx.font = "500 30px 'Noto Sans', sans-serif";
    for (const line of wrap(ctx, card.practical_takeaway, 952).slice(0, 2)) {
      ctx.fillText(line, 64, y + 28);
      y += 40;
    }
  }

  ctx.fillStyle = "#8A7340";
  ctx.font = "500 24px 'Noto Sans', sans-serif";
  ctx.fillText(`${card.work.title}  ·  ${card.stable_ref}`, 64, Math.min(y + 72, 1218));
  void lang;
  return canvas;
}

export async function downloadWisdomCard(card: Card, lang: Lang) {
  const canvas = await renderWisdomCard(card, lang);
  const blob = await new Promise<Blob | null>((resolve) => canvas.toBlob(resolve, "image/png"));
  if (!blob) throw new Error("blob");
  const file = new File([blob], `${card.id}-world-wisdom.png`, { type: "image/png" });
  if (navigator.canShare?.({ files: [file] })) {
    await navigator.share({ files: [file], title: card.headline || card.stable_ref, text: card.simple_meaning?.body || card.original_text });
    return;
  }
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = file.name;
  link.click();
  URL.revokeObjectURL(url);
}
