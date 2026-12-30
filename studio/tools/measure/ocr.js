// Text on frames with macOS Vision, Arabic or Latin. osascript -l JavaScript ocr.js <ar|en|...> a.jpg b.jpg  -> one JSON line per picture: {"img", "h", "lines": [[text, x, y, w, h], ...]} (0..1, from the top left)
ObjC.import('Foundation'); ObjC.import('AppKit'); ObjC.import('Vision');
function run(argv) {
  const L = argv[0] === 'ar' ? ['ar-SA', 'en-US'] : [({ en: 'en-US', fr: 'fr-FR', es: 'es-ES', de: 'de-DE', ru: 'ru-RU', it: 'it-IT', tr: 'tr-TR', pt: 'pt-BR' })[argv[0]] || 'en-US', 'en-US'], out = [];
  for (const p of argv.slice(1)) {
    const im = $.NSImage.alloc.initWithContentsOfFile(p); if (im.isNil()) { out.push(JSON.stringify({ img: p, lines: [] })); continue; }
    const q = $.VNRecognizeTextRequest.alloc.init; q.recognitionLevel = 0; q.usesLanguageCorrection = false; q.recognitionLanguages = $([...new Set(L)]); q.minimumTextHeight = 0.012;
    $.VNImageRequestHandler.alloc.initWithURLOptions($.NSURL.fileURLWithPath(p), $({})).performRequestsError($([q]), null); const r = q.results, l = [];
    for (let i = 0; i < (r.isNil() ? 0 : r.count); i++) { const o = r.objectAtIndex(i), c = o.topCandidates(1); if (c.count < 1) continue; const b = o.boundingBox; l.push([c.objectAtIndex(0).string.js, b.origin.x, 1 - b.origin.y - b.size.height, b.size.width, b.size.height]); }
    out.push(JSON.stringify({ img: p, lines: l }));
  }
  return out.join('\n');
}
