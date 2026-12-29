// Run with swift port-ae3d/tools/check_drawables.swift on a Mac desktop.
// Request a hide after startup in a fresh Rally child. Compare with the
// uncapped control, which may or may not reproduce the original timeout.
// --laps N runs the paced trial up to N times, stopping on the first failure.
import AppKit
import Foundation

let build = URL(fileURLWithPath: #filePath).deletingLastPathComponent()
    .deletingLastPathComponent().appendingPathComponent("build")

struct TrialError: LocalizedError {
    let reason: String
    var errorDescription: String? { reason }
}

func trial(control: Bool, directory: URL = build, lap: Int? = nil) throws {
    let name = control ? "uncapped" : "paced"
    let label = lap.map { "lap-\($0)" } ?? "drawable-\(name)"
    let log = directory.appendingPathComponent("\(label).log")
    let game = Process()
    game.executableURL = build.appendingPathComponent("rally")
    var env = ProcessInfo.processInfo.environment
    for key in ["AE3D_FRAMES", "AE3D_TICK", "AE3D_HIDDEN", "RALLY_CAPTURE_TICKS"] {
        env.removeValue(forKey: key)
    }
    env["AE3D_FRAME_CAP"] = control ? "0" : nil
    env["AE3D_API"] = "vulkan"
    env["AE3D_PRESENT"] = control ? "fifo" : nil
    env["RALLY_LAP_TEST"] = control ? "2" : "1"
    env["RALLY_PROFILE"] = "1"
    env["AE3D_PROFILE"] = "1"
    env["AE3D_PROFILE_FROM"] = "2"
    env["AE3D_PROFILE_WORST"] = "5"
    env["RALLY_BENCH"] = "0"
    env["RALLY_QUALITY"] = "2"
    env["MVK_CONFIG_LOG_LEVEL"] = "3"
    env["MVK_CONFIG_PERFORMANCE_TRACKING"] = "1"
    env["MVK_CONFIG_ACTIVITY_PERFORMANCE_LOGGING_STYLE"] = "2"
    game.environment = env
    try Data().write(to: log)
    let output = try FileHandle(forWritingTo: log)
    defer { try? output.close() }
    game.standardOutput = output
    // MoltenVK writes to stderr during shutdown while Rally may still
    // have buffered samples. Avoid splicing counters into driving records.
    let counters = log.deletingPathExtension().appendingPathExtension("mvk.log")
    try Data().write(to: counters)
    let diagnostics = try FileHandle(forWritingTo: counters)
    defer { try? diagnostics.close() }
    game.standardError = diagnostics
    try game.run()
    defer { if game.isRunning { game.terminate() } }

    // Wait for actual driving samples so a cold pipeline build cannot
    // put the transition inside either of the two startup frames.
    let deadline = Date().addingTimeInterval(110)
    while game.isRunning && Date() < deadline {
        if try String(contentsOf: log, encoding: .utf8).contains("\nsample ") { break }
        Thread.sleep(forTimeInterval: 0.05)
    }
    guard game.isRunning, Date() < deadline,
          let app = NSRunningApplication(processIdentifier: game.processIdentifier)
    else { throw TrialError(reason: "No running game, inspect \(log.path)") }
    // FIFO can run smoothly at first, then fill its drawable pool.
    // Also exercise a transition well into the mixed-camera lap.
    let clock = ProcessInfo.processInfo
    let driving = clock.systemUptime
    let events = control ? [0.0, 2.0] : [0.0, 2.0, 28.0, 30.0]
    var next = 0
    // A separate descriptor observes flushed samples without moving
    // the child's write offset. Sample only after the test budget is lost.
    let reader = try FileHandle(forReadingFrom: log)
    defer { try? reader.close() }
    var size = try reader.seekToEnd()
    var progress = driving
    var sampler: Process?
    let capture = !control || CommandLine.arguments.contains("--sample-control")
    let trace = directory.appendingPathComponent("hitch-\(name)-\(game.processIdentifier)")
    while game.isRunning && Date() < deadline {
        let now = clock.systemUptime
        if next < events.count && now - driving >= events[next] {
            if next.isMultiple(of: 2) { app.hide() } else { app.unhide() }
            next += 1
        }
        let end = try reader.seekToEnd()
        if end != size {
            size = end
            progress = now
        } else if capture && sampler == nil && now - progress >= 0.1 && game.isRunning {
            let sample = Process()
            sample.executableURL = URL(fileURLWithPath: "/usr/bin/sample")
            sample.arguments = [String(game.processIdentifier), "1", "2", "-file",
                                trace.appendingPathExtension("sample").path]
            sampler = sample
            print("No update at +\(now - driving) s, log byte \(size), sampling \(trace.path)")
            do { try sample.run() }
            catch { print("Stack sampling unavailable: \(error)") }
        }
        Thread.sleep(forTimeInterval: 0.01)
    }
    if sampler?.isRunning == true { sampler?.waitUntilExit() }
    if sampler != nil && lap == nil {
        for file in [log, counters] {
            try FileManager.default.copyItem(at: file, to: trace.appendingPathExtension(file.lastPathComponent))
        }
    }
    guard next == events.count else { throw TrialError(reason: "Game ended before window events completed") }
    guard !game.isRunning, game.terminationStatus == 0 else {
        throw TrialError(reason: "Trial failed, inspect \(log.path)")
    }
    let lines = try String(contentsOf: log, encoding: .utf8).split(separator: "\n")
    let stats = try String(contentsOf: counters, encoding: .utf8).split(separator: "\n")
    guard let config = lines.first(where: { $0.hasPrefix("startup present ") }),
          let timing = stats.first(where: { $0.contains("Retrieve a CAMetalDrawable") }),
          let peak = Double(timing.components(separatedBy: "max: ").last?.split(separator: " ").first ?? ""),
          let worst = try lines.filter({ $0.hasPrefix("sample ") }).map({ line -> Double in
              let fields = line.split(separator: " ")
              guard fields.count == 6, let ms = Double(fields[1]) else {
                  throw TrialError(reason: "Malformed driving sample")
              }
              return ms
          }).max()
    else { throw TrialError(reason: "Missing presentation timings, inspect \(log.path)") }
    print("\(name) \(config)  max drawable \(peak) ms  worst frame \(worst) ms")
    let fields = config.split(separator: " ")
    guard fields.count == 7, fields[2] == (control ? "0" : "2"),
          lines.contains(where: { $0.hasPrefix("finish ") }) else {
        throw TrialError(reason: "Unexpected presentation mode or incomplete run")
    }
    if !control {
        guard fields[4] == fields[6], fields[6] != "0",
              peak < 100, worst < 100 else {
            throw TrialError(reason: "Pacing regression, inspect \(log.path)")
        }
    }
}

do {
    let args = Array(CommandLine.arguments.dropFirst())
    if args.first == "--laps" {
        guard args.count == 2, let count = Int(args[1]), count > 0 else {
            throw TrialError(reason: "Expected --laps followed by a positive integer")
        }
        let directory = build.appendingPathComponent("watch-\(UUID().uuidString)")
        try FileManager.default.createDirectory(at: directory, withIntermediateDirectories: false)
        print("Saving traces in \(directory.path)")
        for lap in 1...count {
            print("Lap \(lap)/\(count) starting at \(Date())")
            fflush(stdout)
            try trial(control: false, directory: directory, lap: lap)
        }
    } else {
        try trial(control: true)
        try trial(control: false)
    }
} catch {
    print(error.localizedDescription)
    exit(1)
}
