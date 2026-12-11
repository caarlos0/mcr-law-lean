import AppKit
import CoreGraphics
import Foundation
import ImageIO
import PDFKit
import Vision

struct ObsLine {
    let text: String
    let minX: CGFloat
    let midY: CGFloat
    let height: CGFloat
    let confidence: Float
}

func renderPage(_ page: PDFPage, dpi: CGFloat) -> CGImage? {
    let bounds = page.bounds(for: .mediaBox)
    let scale = dpi / 72.0
    let width = max(1, Int(bounds.width * scale))
    let height = max(1, Int(bounds.height * scale))
    guard let cs = CGColorSpace(name: CGColorSpace.sRGB),
          let ctx = CGContext(
              data: nil,
              width: width,
              height: height,
              bitsPerComponent: 8,
              bytesPerRow: 0,
              space: cs,
              bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue
          )
    else { return nil }

    ctx.setFillColor(CGColor(red: 1, green: 1, blue: 1, alpha: 1))
    ctx.fill(CGRect(x: 0, y: 0, width: width, height: height))
    ctx.scaleBy(x: scale, y: scale)
    ctx.translateBy(x: -bounds.origin.x, y: -bounds.origin.y)
    page.draw(with: .mediaBox, to: ctx)
    return ctx.makeImage()
}

func recognize(_ image: CGImage, orientation: CGImagePropertyOrientation) -> (String, Double, String?) {
    let req = VNRecognizeTextRequest()
    req.recognitionLevel = .accurate
    req.recognitionLanguages = ["pt-BR", "en-US"]
    req.usesLanguageCorrection = true

    let handler = VNImageRequestHandler(cgImage: image, orientation: orientation, options: [:])
    do {
        try handler.perform([req])
    } catch {
        return ("", 0, "\(error)")
    }

    guard let results = req.results, !results.isEmpty else {
        return ("", 0, nil)
    }

    var items: [ObsLine] = []
    var score: Double = 0
    for obs in results {
        guard let top = obs.topCandidates(1).first else { continue }
        let s = top.string.trimmingCharacters(in: .whitespacesAndNewlines)
        if s.isEmpty { continue }
        let box = obs.boundingBox
        items.append(ObsLine(
            text: s,
            minX: box.minX,
            midY: box.midY,
            height: box.height,
            confidence: top.confidence
        ))
        // Score favors real alphabetic words with high confidence
        let alphaCount = s.unicodeScalars.filter { CharacterSet.letters.contains($0) }.count
        if alphaCount >= 3 {
            score += Double(alphaCount) * Double(top.confidence)
        }
    }

    // Group observations into visual rows (top-to-bottom: higher midY first in Vision coords)
    items.sort { $0.midY > $1.midY }
    var rows: [[ObsLine]] = []
    for item in items {
        if let lastIdx = rows.indices.last {
            let ref = rows[lastIdx][0]
            let tol = max(ref.height, item.height) * 0.55
            if abs(ref.midY - item.midY) <= tol {
                rows[lastIdx].append(item)
                continue
            }
        }
        rows.append([item])
    }

    let lines = rows.map { row -> String in
        row.sorted { $0.minX < $1.minX }
            .map { $0.text }
            .joined(separator: "  ")
    }
    return (lines.joined(separator: "\n"), score, nil)
}

var rawArgs = Array(CommandLine.arguments.dropFirst())
var jsonMode = false
if let idx = rawArgs.firstIndex(of: "--json") {
    jsonMode = true
    rawArgs.remove(at: idx)
}

guard !rawArgs.isEmpty else {
    FileHandle.standardError.write(Data("usage: vision_ocr [--json] <pdf_path> [max_pages] [dpi]\n".utf8))
    exit(2)
}

let pdfURL = URL(fileURLWithPath: rawArgs[0])
let maxPages = rawArgs.count >= 2 ? (Int(rawArgs[1]) ?? 30) : 30
let dpi = rawArgs.count >= 3 ? CGFloat(Double(rawArgs[2]) ?? 200.0) : 200.0

guard let doc = PDFDocument(url: pdfURL) else {
    FileHandle.standardError.write(Data("failed to open PDF\n".utf8))
    exit(1)
}

let pagesTotal = doc.pageCount
let pagesExpected = min(pagesTotal, maxPages)
var pagesProcessed = 0
var pagesWithText = 0
var pagesOut: [String] = []
var errors: [String] = []

for i in 0..<pagesExpected {
    let pageNum = i + 1
    guard let page = doc.page(at: i), let img = renderPage(page, dpi: dpi) else {
        errors.append("page \(pageNum): failed to render PDF page")
        continue
    }
    pagesProcessed += 1
    let (upText, upScore, upErr) = recognize(img, orientation: .up)
    if let err = upErr {
        errors.append("page \(pageNum) (.up): \(err)")
    }

    // Always test 90°/270° if upright score looks low OR page has many short lines (sideways table)
    let upLines = upText.split(separator: "\n")
    let avgLineLen = upLines.isEmpty ? 0.0 : Double(upText.count) / Double(upLines.count)
    var bestText = upText
    var bestScore = upScore

    if upErr == nil && (upScore < 400 || avgLineLen < 22) {
        for (label, orient) in [(".right", CGImagePropertyOrientation.right), (".left", CGImagePropertyOrientation.left)] {
            let (t, sc, rotErr) = recognize(img, orientation: orient)
            if let err = rotErr {
                errors.append("page \(pageNum) (\(label)): \(err)")
                continue
            }
            if sc > bestScore * 1.15 {
                bestScore = sc
                bestText = t
            }
        }
    }

    if !bestText.isEmpty {
        pagesWithText += 1
        pagesOut.append(bestText)
    }
}

let combinedText = pagesOut.joined(separator: "\n\n")
if !errors.isEmpty {
    let summary = errors.joined(separator: "; ") + "\n"
    FileHandle.standardError.write(Data(summary.utf8))
}

if jsonMode {
    let payload: [String: Any] = [
        "pages_total": pagesTotal,
        "pages_expected": pagesExpected,
        "pages_processed": pagesProcessed,
        "pages_with_text": pagesWithText,
        "errors": errors,
        "text": combinedText,
    ]
    if let data = try? JSONSerialization.data(withJSONObject: payload, options: []),
       let jsonStr = String(data: data, encoding: .utf8) {
        print(jsonStr)
    }
} else {
    print(combinedText)
}

if pagesExpected > 0 && pagesWithText == 0 && !errors.isEmpty {
    exit(1)
}
