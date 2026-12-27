#include <limits.h>
#include <stdlib.h>
#ifdef __APPLE__
#include <mach-o/dyld.h>
#endif

// Called once at startup. Keep the resolved path alive for Aether.
const char *rally_executable(void) {
    static char resolved[PATH_MAX];
#ifdef __APPLE__
    char path[PATH_MAX];
    uint32_t size = sizeof path;
    if (_NSGetExecutablePath(path, &size) != 0) return NULL;
#else
    const char *path = "/proc/self/exe";
#endif
    return realpath(path, resolved);
}
