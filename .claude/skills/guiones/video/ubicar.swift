// Ubica una frase en la imagen de una página y da su caja para «resaltar».
// Uso: ubicar PAGINA.png "frase"   (con "*" en vez de una frase, todos los renglones de la página)
// Imprime una línea por renglón que la contiene: x0 y0 x1 y1 (fracciones, origen arriba a la izquierda) y el texto leído.
// Solo da cajas: la cita se copia leyendo la página, nunca de esta salida.
import Foundation
import ImageIO
import Vision

func salir(_ m: String, _ codigo: Int32 = 1) -> Never {
    FileHandle.standardError.write(("ubicar: " + m + "\n").data(using: .utf8)!)
    exit(codigo)
}

let args = CommandLine.arguments
guard args.count == 3 else { salir("uso: ubicar PAGINA.png \"frase\"", 2) }
let url = URL(fileURLWithPath: args[1])
let frase = args[2].split(whereSeparator: { $0.isWhitespace }).joined(separator: " ")
guard !frase.isEmpty else { salir("la frase está vacía", 2) }
guard let fuente = CGImageSourceCreateWithURL(url as CFURL, nil),
      let imagen = CGImageSourceCreateImageAtIndex(fuente, 0, nil) else { salir("no pude abrir \(args[1])") }

let pedido = VNRecognizeTextRequest()
pedido.recognitionLevel = .accurate
pedido.usesLanguageCorrection = true
let disponibles = (try? pedido.supportedRecognitionLanguages()) ?? []
let idiomas = ["es-MX", "es-ES"].filter { disponibles.contains($0) }
pedido.recognitionLanguages = idiomas.isEmpty ? ["es-ES"] : idiomas
do { try VNImageRequestHandler(cgImage: imagen, options: [:]).perform([pedido]) } catch { salir("Vision falló: \(error.localizedDescription)") }

let es = Locale(identifier: "es_MX")
var hallados = 0
for obs in pedido.results ?? [] {
    guard let c = obs.topCandidates(1).first else { continue }
    let texto = c.string
    let todo = frase == "*" ? texto.startIndex..<texto.endIndex : nil
    guard let r = todo ?? texto.range(of: frase, options: [.caseInsensitive, .diacriticInsensitive], range: nil, locale: es) else { continue }
    let caja = (try? c.boundingBox(for: r))?.boundingBox ?? obs.boundingBox
    print(String(format: "%.4f %.4f %.4f %.4f", caja.minX, 1 - caja.maxY, caja.maxX, 1 - caja.minY) + "  " + texto)
    hallados += 1
}
if hallados == 0 { salir("no encontré «\(frase)» en un solo renglón") }
