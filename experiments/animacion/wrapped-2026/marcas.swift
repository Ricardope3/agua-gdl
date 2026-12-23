// marcas.swift <frame.png> ...: for each frame, the text Vision reads (string and box) and the faces it finds, as one JSON line per frame.
// Boxes are in the image's pixels, top-left origin: [x, y, w, h]. videos_b.py uses it to find the TikTok watermark (a moving overlay with the
// uploader's name, kept out of the film) and the child's face in the Colmena clip (blurred in every frame). Run: swift marcas.swift a.png b.png
import Foundation
import Vision
import AppKit

func caja(_ r: CGRect, _ w: Int, _ h: Int) -> [Int] {
  [Int((r.minX * CGFloat(w)).rounded()), Int(((1 - r.maxY) * CGFloat(h)).rounded()), Int((r.width * CGFloat(w)).rounded()), Int((r.height * CGFloat(h)).rounded())]
}
for ruta in CommandLine.arguments.dropFirst() {
  guard let im = NSImage(contentsOfFile: ruta), let cg = im.cgImage(forProposedRect: nil, context: nil, hints: nil) else {
    print("{\"f\": \"\((ruta as NSString).lastPathComponent)\", \"error\": \"no abre\"}"); continue }
  let w = cg.width, h = cg.height
  let texto = VNRecognizeTextRequest(); texto.recognitionLevel = .accurate; texto.usesLanguageCorrection = false; texto.minimumTextHeight = 0.008
  let caras = VNDetectFaceRectanglesRequest()
  do { try VNImageRequestHandler(cgImage: cg, options: [:]).perform([texto, caras]) }
  catch { print("{\"f\": \"\((ruta as NSString).lastPathComponent)\", \"error\": \"Vision\"}"); continue }
  var t: [[String: Any]] = []
  for o in texto.results ?? [] { if let c = o.topCandidates(1).first { t.append(["s": c.string, "b": caja(o.boundingBox, w, h)]) } }
  let f = (caras.results ?? []).map { ["b": caja($0.boundingBox, w, h), "c": Double($0.confidence)] as [String: Any] }
  let j = try! JSONSerialization.data(withJSONObject: ["f": (ruta as NSString).lastPathComponent, "w": w, "h": h, "texto": t, "caras": f])
  print(String(data: j, encoding: .utf8)!)
}
