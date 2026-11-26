#include <signal.h>
#include <sys/prctl.h>
#include <unistd.h>

int main(int argc, char **argv) {
    pid_t parent = getppid();
    if (argc < 2 || parent <= 1 || prctl(PR_SET_PDEATHSIG, SIGKILL) || getppid() != parent) {
        return 126;
    }
    execv(argv[1], argv + 1);
    return 126;
}
