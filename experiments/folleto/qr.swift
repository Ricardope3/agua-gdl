// Writes a QR code as an SVG of 1-unit squares, like qr-folleto.svg, with macOS's own CoreImage generator.
// Usage: swift qr.swift URL out.svg
import CoreImage
import Foundation

let args = CommandLine.arguments
guard args.count == 3, let f = CIFilter(name: "CIQRCodeGenerator") else { fatalError("usage: swift qr.swift URL out.svg") }
f.setValue(args[1].data(using: .utf8), forKey: "inputMessage")
f.setValue("M", forKey: "inputCorrectionLevel")
let img = f.outputImage!
let ctx = CIContext()
let w = Int(img.extent.width), h = Int(img.extent.height)  // CoreImage adds a 1-module white margin
var px = [UInt8](repeating: 0, count: w * h * 4)
ctx.render(img, toBitmap: &px, rowBytes: w * 4, bounds: img.extent, format: .RGBA8, colorSpace: CGColorSpaceCreateDeviceRGB())
let n = w - 2
var d = ""
for y in 0..<n { for x in 0..<n where px[((y + 1) * w + x + 1) * 4] < 128 { d += "M\(x) \(y)h1v1h-1z" } }
let svg = "<svg xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"-2 -2 \(n + 4) \(n + 4)\" shape-rendering=\"crispEdges\"><rect x=\"-2\" y=\"-2\" width=\"\(n + 4)\" height=\"\(n + 4)\" fill=\"#fff\"/><path d=\"\(d)\" fill=\"#000\"/></svg>\n"
try! svg.write(toFile: args[2], atomically: true, encoding: .utf8)
print("\(args[2]): \(n)x\(n) modules")
