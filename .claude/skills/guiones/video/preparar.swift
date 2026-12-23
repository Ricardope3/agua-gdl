// Normaliza una toma del iPhone a 1080x1920, 30 cuadros/s, SDR Rec.709, y saca la máscara de la persona.
// Uso: preparar IN.mov OUTDIR [--sin-mascara] [--calidad fast|balanced|accurate]
// Escribe OUTDIR/<base>.norm.mp4 (solo video) y OUTDIR/<base>.mask.mp4 (máscara gris, mismos cuadros).
import AVFoundation
import Accelerate
import CoreImage
import Foundation
import Vision

let ancho = 1080
let alto = 1920
let fps: Int32 = 30

func salir(_ m: String) -> Never {
    FileHandle.standardError.write(("preparar: " + m + "\n").data(using: .utf8)!)
    exit(1)
}

var conMascara = true
var calidad = VNGeneratePersonSegmentationRequest.QualityLevel.balanced
var posicionales: [String] = []
var argumentos = Array(CommandLine.arguments.dropFirst())
while !argumentos.isEmpty {
    let a = argumentos.removeFirst()
    switch a {
    case "--sin-mascara":
        conMascara = false
    case "--calidad":
        guard !argumentos.isEmpty else { salir("falta el valor de --calidad") }
        switch argumentos.removeFirst() {
        case "balanced": calidad = .balanced
        case "accurate": calidad = .accurate
        case "fast": calidad = .fast
        default: salir("--calidad acepta fast, balanced o accurate")
        }
    default:
        posicionales.append(a)
    }
}
guard posicionales.count == 2 else {
    salir("uso: preparar IN.mov OUTDIR [--sin-mascara] [--calidad fast|balanced|accurate]")
}

let entrada = URL(fileURLWithPath: posicionales[0])
let carpeta = URL(fileURLWithPath: posicionales[1], isDirectory: true)
guard FileManager.default.fileExists(atPath: entrada.path) else { salir("no existe \(entrada.path)") }
try? FileManager.default.createDirectory(at: carpeta, withIntermediateDirectories: true)
let base = entrada.deletingPathExtension().lastPathComponent
let inicio = Date()

func etiqueta709(_ pb: CVPixelBuffer) {
    CVBufferSetAttachment(pb, kCVImageBufferColorPrimariesKey, kCVImageBufferColorPrimaries_ITU_R_709_2, .shouldPropagate)
    CVBufferSetAttachment(pb, kCVImageBufferTransferFunctionKey, kCVImageBufferTransferFunction_ITU_R_709_2, .shouldPropagate)
    CVBufferSetAttachment(pb, kCVImageBufferYCbCrMatrixKey, kCVImageBufferYCbCrMatrix_ITU_R_709_2, .shouldPropagate)
}

final class Escritor {
    let w: AVAssetWriter
    let entrada: AVAssetWriterInput
    let adaptador: AVAssetWriterInputPixelBufferAdaptor

    init(_ url: URL, bitrate: Int) {
        try? FileManager.default.removeItem(at: url)
        do { w = try AVAssetWriter(outputURL: url, fileType: .mp4) } catch { salir("no pude crear \(url.path): \(error.localizedDescription)") }
        let ajustes: [String: Any] = [
            AVVideoCodecKey: AVVideoCodecType.h264,
            AVVideoWidthKey: ancho,
            AVVideoHeightKey: alto,
            AVVideoColorPropertiesKey: [
                AVVideoColorPrimariesKey: AVVideoColorPrimaries_ITU_R_709_2,
                AVVideoTransferFunctionKey: AVVideoTransferFunction_ITU_R_709_2,
                AVVideoYCbCrMatrixKey: AVVideoYCbCrMatrix_ITU_R_709_2,
            ],
            AVVideoCompressionPropertiesKey: [
                AVVideoAverageBitRateKey: bitrate,
                AVVideoProfileLevelKey: AVVideoProfileLevelH264HighAutoLevel,
                AVVideoExpectedSourceFrameRateKey: Int(fps),
                AVVideoMaxKeyFrameIntervalKey: Int(fps),
            ],
        ]
        entrada = AVAssetWriterInput(mediaType: .video, outputSettings: ajustes)
        entrada.expectsMediaDataInRealTime = false
        adaptador = AVAssetWriterInputPixelBufferAdaptor(assetWriterInput: entrada, sourcePixelBufferAttributes: [
            kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32BGRA,
            kCVPixelBufferWidthKey as String: ancho,
            kCVPixelBufferHeightKey as String: alto,
            kCVPixelBufferIOSurfacePropertiesKey as String: [String: Any](),
        ])
        guard w.canAdd(entrada) else { salir("el escritor no acepta video H.264") }
        w.add(entrada)
        guard w.startWriting() else { salir("no pude empezar a escribir: \(w.error?.localizedDescription ?? "")") }
        w.startSession(atSourceTime: .zero)
    }

    func buffer() -> CVPixelBuffer {
        var pb: CVPixelBuffer?
        guard let pool = adaptador.pixelBufferPool, CVPixelBufferPoolCreatePixelBuffer(nil, pool, &pb) == kCVReturnSuccess, let b = pb else {
            salir("sin memoria para un cuadro")
        }
        return b
    }

    func agrega(_ pb: CVPixelBuffer, _ t: CMTime) {
        while !entrada.isReadyForMoreMediaData {
            if w.status == .failed { salir("falló la escritura: \(w.error?.localizedDescription ?? "")") }
            usleep(1000)
        }
        if !adaptador.append(pb, withPresentationTime: t) {
            salir("no pude escribir un cuadro: \(w.error?.localizedDescription ?? "")")
        }
    }

    func cierra() async {
        entrada.markAsFinished()
        await w.finishWriting()
        if w.status != .completed { salir("no se cerró el archivo: \(w.error?.localizedDescription ?? "")") }
    }
}

let asset = AVURLAsset(url: entrada)
let pistas: [AVAssetTrack]
do { pistas = try await asset.loadTracks(withMediaType: .video) } catch { salir("no pude leer \(entrada.lastPathComponent): \(error.localizedDescription)") }
guard !pistas.isEmpty else { salir("\(entrada.lastPathComponent) no tiene video") }

let composicion = AVMutableVideoComposition(propertiesOf: asset)
composicion.frameDuration = CMTime(value: 1, timescale: fps)
composicion.colorPrimaries = AVVideoColorPrimaries_ITU_R_709_2
composicion.colorTransferFunction = AVVideoTransferFunction_ITU_R_709_2
composicion.colorYCbCrMatrix = AVVideoYCbCrMatrix_ITU_R_709_2

let lector: AVAssetReader
do { lector = try AVAssetReader(asset: asset) } catch { salir("no pude abrir el lector: \(error.localizedDescription)") }
let salidaLector = AVAssetReaderVideoCompositionOutput(videoTracks: pistas, videoSettings: [
    kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32BGRA,
])
salidaLector.videoComposition = composicion
salidaLector.alwaysCopiesSampleData = false
guard lector.canAdd(salidaLector) else { salir("no pude leer el video compuesto") }
lector.add(salidaLector)

let contexto = CIContext(options: [.workingColorSpace: NSNull(), .outputColorSpace: NSNull(), .cacheIntermediates: false])
let norm = Escritor(carpeta.appendingPathComponent(base + ".norm.mp4"), bitrate: 20_000_000)
let mascara: Escritor? = conMascara ? Escritor(carpeta.appendingPathComponent(base + ".mask.mp4"), bitrate: 6_000_000) : nil

let pedido = VNGeneratePersonSegmentationRequest()
pedido.qualityLevel = calidad
pedido.outputPixelFormat = kCVPixelFormatType_OneComponent8
let secuencia = VNSequenceRequestHandler()
let total = ancho * alto
var nueva = [UInt8](repeating: 0, count: total)
var suavizada = [UInt8](repeating: 0, count: total)
var unos = [UInt8](repeating: 255, count: total)
var primera = true
var tamMascara = ""

func escala(_ m: CVPixelBuffer) {
    CVPixelBufferLockBaseAddress(m, .readOnly)
    defer { CVPixelBufferUnlockBaseAddress(m, .readOnly) }
    var src = vImage_Buffer(data: CVPixelBufferGetBaseAddress(m), height: vImagePixelCount(CVPixelBufferGetHeight(m)),
                            width: vImagePixelCount(CVPixelBufferGetWidth(m)), rowBytes: CVPixelBufferGetBytesPerRow(m))
    nueva.withUnsafeMutableBytes { p in
        var dst = vImage_Buffer(data: p.baseAddress, height: vImagePixelCount(alto), width: vImagePixelCount(ancho), rowBytes: ancho)
        let e = vImageScale_Planar8(&src, &dst, nil, vImage_Flags(kvImageHighQualityResampling))
        if e != kvImageNoError { salir("vImage no pudo escalar la máscara (\(e))") }
    }
}

func suaviza() {
    if primera {
        suavizada = nueva
        primera = false
        return
    }
    nueva.withUnsafeBufferPointer { n in
        suavizada.withUnsafeMutableBufferPointer { s in
            for k in 0..<total {
                let actual: UInt16 = UInt16(n[k]) &* 6
                let previa: UInt16 = UInt16(s[k]) &* 4
                s[k] = UInt8((actual &+ previa &+ 5) / 10)
            }
        }
    }
}

func escribeGris(_ pb: CVPixelBuffer) {
    CVPixelBufferLockBaseAddress(pb, [])
    defer { CVPixelBufferUnlockBaseAddress(pb, []) }
    var dst = vImage_Buffer(data: CVPixelBufferGetBaseAddress(pb), height: vImagePixelCount(alto), width: vImagePixelCount(ancho),
                            rowBytes: CVPixelBufferGetBytesPerRow(pb))
    suavizada.withUnsafeMutableBytes { g in
        unos.withUnsafeMutableBytes { u in
            var b = vImage_Buffer(data: g.baseAddress, height: vImagePixelCount(alto), width: vImagePixelCount(ancho), rowBytes: ancho)
            var v = b
            var r = b
            var a = vImage_Buffer(data: u.baseAddress, height: vImagePixelCount(alto), width: vImagePixelCount(ancho), rowBytes: ancho)
            // Bytes en memoria BGRA: el primer plano va al byte 0 (B) y el cuarto al byte 3 (A).
            let e = vImageConvert_Planar8toARGB8888(&b, &v, &r, &a, &dst, vImage_Flags(kvImageNoFlags))
            if e != kvImageNoError { salir("vImage no pudo escribir la máscara (\(e))") }
        }
    }
}

guard lector.startReading() else { salir("no pude empezar a leer: \(lector.error?.localizedDescription ?? "")") }
var cuadros = 0
var ultimo: Int64 = -1
let lienzo = CGRect(x: 0, y: 0, width: ancho, height: alto)

while let muestra = salidaLector.copyNextSampleBuffer() {
    guard let fuente = CMSampleBufferGetImageBuffer(muestra) else { continue }
    let n = Int64((CMTimeGetSeconds(CMSampleBufferGetPresentationTimeStamp(muestra)) * Double(fps)).rounded())
    if n <= ultimo { continue }
    ultimo = n
    let t = CMTime(value: n, timescale: fps)

    var imagen = CIImage(cvPixelBuffer: fuente, options: [.colorSpace: NSNull()])
    let w = imagen.extent.width
    let h = imagen.extent.height
    let s = max(CGFloat(ancho) / w, CGFloat(alto) / h)
    if abs(s - 1) > 0.0001 {
        imagen = imagen.clampedToExtent().applyingFilter("CILanczosScaleTransform", parameters: [
            kCIInputScaleKey: s, kCIInputAspectRatioKey: 1.0,
        ])
    }
    imagen = imagen.transformed(by: CGAffineTransform(translationX: (CGFloat(ancho) - w * s) / 2, y: (CGFloat(alto) - h * s) / 2))
        .cropped(to: lienzo)
    let cuadro = norm.buffer()
    contexto.render(imagen, to: cuadro, bounds: lienzo, colorSpace: nil)
    etiqueta709(cuadro)

    if let mascara = mascara {
        do { try secuencia.perform([pedido], on: cuadro) } catch { salir("Vision falló en el cuadro \(cuadros): \(error.localizedDescription)") }
        guard let m = pedido.results?.first?.pixelBuffer else { salir("Vision no dio máscara en el cuadro \(cuadros)") }
        if tamMascara.isEmpty { tamMascara = "\(CVPixelBufferGetWidth(m))x\(CVPixelBufferGetHeight(m))" }
        escala(m)
        suaviza()
        let gris = mascara.buffer()
        escribeGris(gris)
        etiqueta709(gris)
        norm.agrega(cuadro, t)
        mascara.agrega(gris, t)
    } else {
        norm.agrega(cuadro, t)
    }
    cuadros += 1
}
if lector.status == .failed { salir("falló la lectura: \(lector.error?.localizedDescription ?? "")") }
guard cuadros > 0 else { salir("no salió ningún cuadro de \(entrada.lastPathComponent)") }
await norm.cierra()
if let mascara = mascara { await mascara.cierra() }

let extra = tamMascara.isEmpty ? "" : " · máscara de Vision \(tamMascara)"
print(String(format: "preparar: %d cuadros · %.2f s de video · %.1f s de proceso", cuadros, Double(cuadros) / Double(fps), Date().timeIntervalSince(inicio)) + extra)
