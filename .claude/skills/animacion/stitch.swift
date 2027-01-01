import AVFoundation
import CoreGraphics
import ImageIO
import UniformTypeIdentifiers

// usage: stitch <out.mp4> <fps> <part> …   part = video.mp4:F0-F1 (frames F0..F1-1) or a folder of 000000.png … (all, in name order)
//        stitch --frame <video.mp4> <n> <out.png> [<n> <out.png> …]   writes those frames as PNG, in one pass
//        stitch --diff <a.png> <b.png>              prints the mean absolute difference per channel (0–255)
// Re-encodes everything as H.264 at 8 Mb/s, no audio, like encode.swift. Stitch from the original render each time, not from an earlier stitch.
let a = CommandLine.arguments

func loadPNG(_ p: String) -> CGImage {
  let src = CGImageSourceCreateWithURL(URL(fileURLWithPath: p) as CFURL, nil)!
  return CGImageSourceCreateImageAtIndex(src, 0, nil)!
}
func rgba(_ img: CGImage) -> [UInt8] {
  var px = [UInt8](repeating: 0, count: img.width * img.height * 4)
  let ctx = CGContext(data: &px, width: img.width, height: img.height, bitsPerComponent: 8, bytesPerRow: img.width * 4,
                      space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue)!
  ctx.draw(img, in: CGRect(x: 0, y: 0, width: img.width, height: img.height))
  return px
}
func reader(_ path: String) -> (AVAssetReader, AVAssetReaderTrackOutput) {
  let asset = AVURLAsset(url: URL(fileURLWithPath: path))
  let track = asset.tracks(withMediaType: .video)[0]
  let r = try! AVAssetReader(asset: asset)
  let o = AVAssetReaderTrackOutput(track: track, outputSettings: [kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32ARGB])
  o.alwaysCopiesSampleData = false
  r.add(o); r.startReading()
  return (r, o)
}

if a[1] == "--frame" {
  var want = [Int: String]()
  for k in stride(from: 3, to: a.count - 1, by: 2) { want[Int(a[k])!] = a[k + 1] }
  let (_, o) = reader(a[2]); var i = 0
  while !want.isEmpty, let s = o.copyNextSampleBuffer() {
    guard let pb = CMSampleBufferGetImageBuffer(s) else { continue }
    if let dest = want.removeValue(forKey: i) {
      CVPixelBufferLockBaseAddress(pb, .readOnly)
      let ctx = CGContext(data: CVPixelBufferGetBaseAddress(pb), width: CVPixelBufferGetWidth(pb), height: CVPixelBufferGetHeight(pb), bitsPerComponent: 8,
                          bytesPerRow: CVPixelBufferGetBytesPerRow(pb), space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGImageAlphaInfo.noneSkipFirst.rawValue)!
      let img = ctx.makeImage()!
      CVPixelBufferUnlockBaseAddress(pb, .readOnly)
      let d = CGImageDestinationCreateWithURL(URL(fileURLWithPath: dest) as CFURL, UTType.png.identifier as CFString, 1, nil)!
      CGImageDestinationAddImage(d, img, nil); CGImageDestinationFinalize(d)
    }
    i += 1
  }
  if !want.isEmpty { print("\(a[2]) has \(i) frames, no frame \(want.keys.sorted())"); exit(1) }
  exit(0)
}
if a[1] == "--diff" {
  let x = rgba(loadPNG(a[2])), y = rgba(loadPNG(a[3]))
  guard x.count == y.count else { print("sizes differ"); exit(1) }
  var s = 0
  for k in stride(from: 0, to: x.count, by: 4) { s += abs(Int(x[k]) - Int(y[k])) + abs(Int(x[k+1]) - Int(y[k+1])) + abs(Int(x[k+2]) - Int(y[k+2])) }
  print(String(format: "%.2f", Double(s) / Double(x.count / 4 * 3))); exit(0)
}

let out = URL(fileURLWithPath: a[1]), fps = Int32(a[2])!
let parts = Array(a[3...])
var w = 0, h = 0
for p in parts {  // size from the first part
  if p.contains(".mp4:") { let t = AVURLAsset(url: URL(fileURLWithPath: String(p.split(separator: ":")[0]))).tracks(withMediaType: .video)[0]; w = Int(t.naturalSize.width); h = Int(t.naturalSize.height) }
  else { let n = try! FileManager.default.contentsOfDirectory(atPath: p).filter { $0.hasSuffix(".png") }.sorted(); let i = loadPNG(p + "/" + n[0]); w = i.width; h = i.height }
  break
}
try? FileManager.default.removeItem(at: out)
let writer = try! AVAssetWriter(outputURL: out, fileType: .mp4)
let input = AVAssetWriterInput(mediaType: .video, outputSettings: [
  AVVideoCodecKey: AVVideoCodecType.h264, AVVideoWidthKey: w, AVVideoHeightKey: h,
  AVVideoCompressionPropertiesKey: [AVVideoAverageBitRateKey: 8_000_000, AVVideoProfileLevelKey: AVVideoProfileLevelH264HighAutoLevel]])
let adaptor = AVAssetWriterInputPixelBufferAdaptor(assetWriterInput: input, sourcePixelBufferAttributes: [
  kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32ARGB, kCVPixelBufferWidthKey as String: w, kCVPixelBufferHeightKey as String: h])
writer.add(input); writer.startWriting(); writer.startSession(atSourceTime: .zero)
var t: Int64 = 0
func put(_ pb: CVPixelBuffer) {
  precondition(CVPixelBufferGetWidth(pb) == w && CVPixelBufferGetHeight(pb) == h, "frame \(t) is not \(w)x\(h)")
  while !input.isReadyForMoreMediaData { usleep(2000) }
  adaptor.append(pb, withPresentationTime: CMTime(value: t, timescale: fps)); t += 1
}
for p in parts {
  let t0 = t
  if p.contains(".mp4:") {
    let s = p.split(separator: ":"), r = s[1].split(separator: "-"), f0 = Int(r[0])!, f1 = Int(r[1])!
    let (_, o) = reader(String(s[0])); var i = 0
    while i < f1, let sb = o.copyNextSampleBuffer() {
      guard let pb = CMSampleBufferGetImageBuffer(sb) else { continue }
      if i >= f0 { put(pb) }
      i += 1
    }
    precondition(i == f1, "\(s[0]) ends at frame \(i), before \(f1)")
  } else {
    for n in try! FileManager.default.contentsOfDirectory(atPath: p).filter({ $0.hasSuffix(".png") }).sorted() {
      let img = loadPNG(p + "/" + n)
      var pb: CVPixelBuffer?
      CVPixelBufferPoolCreatePixelBuffer(nil, adaptor.pixelBufferPool!, &pb)
      CVPixelBufferLockBaseAddress(pb!, [])
      let ctx = CGContext(data: CVPixelBufferGetBaseAddress(pb!), width: w, height: h, bitsPerComponent: 8, bytesPerRow: CVPixelBufferGetBytesPerRow(pb!),
                          space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGImageAlphaInfo.noneSkipFirst.rawValue)!
      ctx.draw(img, in: CGRect(x: 0, y: 0, width: w, height: h))
      CVPixelBufferUnlockBaseAddress(pb!, [])
      put(pb!)
    }
  }
  print("\(p): \(t - t0) frames")
}
input.markAsFinished()
let done = DispatchSemaphore(value: 0)
writer.finishWriting { done.signal() }; done.wait()
print("\(t) frames \(w)x\(h) @\(fps) -> \(out.path) status \(writer.status.rawValue)")
