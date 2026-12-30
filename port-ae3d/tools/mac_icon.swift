// Draw the coupe's racing number and twin stripes at each icon resolution.
import AppKit

let folder = URL(fileURLWithPath: CommandLine.arguments[1])
for side in [16, 32, 128, 256, 512] {
    for scale in [1, 2] {
        let n = side * scale
        let image = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: n, pixelsHigh: n,
            bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false,
            colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
        NSGraphicsContext.saveGraphicsState()
        NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: image)
        let ctx = NSGraphicsContext.current!.cgContext
        ctx.scaleBy(x: CGFloat(n)/1024, y: CGFloat(n)/1024)
        let badge = NSBezierPath(roundedRect: NSRect(x: 92, y: 92, width: 840, height: 840),
                                 xRadius: 188, yRadius: 188)
        badge.addClip()
        let dark = NSColor(srgbRed: 0.025, green: 0.13, blue: 0.16, alpha: 1)
        let light = NSColor(srgbRed: 0.16, green: 0.44, blue: 0.48, alpha: 1)
        let ivory = NSColor(srgbRed: 0.98, green: 0.96, blue: 0.88, alpha: 1)
        NSGradient(starting: dark, ending: light)!.draw(in: badge, angle: 78)
        ctx.translateBy(x: 512, y: 512)
        ctx.concatenate(CGAffineTransform(a: 1,b: 0,c: 0.19,d: 1,tx: 0,ty: 0))
        for x in [-160, 32] {
            ivory.setFill()
            NSRect(x: CGFloat(x), y: -430, width: 128, height: 860).fill()
        }
        for x in [-200, 168] {
            NSColor.orange.setFill()
            NSRect(x: CGFloat(x), y: -430, width: 32, height: 860).fill()
        }
        dark.setFill()
        NSRect(x: -440,y: -218,width: 880,height: 436).fill()
        let number = NSAttributedString(string: "27", attributes: [
            .font: NSFont.systemFont(ofSize: 460, weight: .black), .foregroundColor: ivory])
        number.draw(at: NSPoint(x: -number.size().width/2, y: -number.size().height/2))
        NSGraphicsContext.restoreGraphicsState()
        let suffix = scale == 2 ? "@2x" : ""
        let file = "icon_\(side)x\(side)\(suffix).png"
        try image.representation(using: .png, properties: [:])!.write(to: folder.appendingPathComponent(file))
    }
}
