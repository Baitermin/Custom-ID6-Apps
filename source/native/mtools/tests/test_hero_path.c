/* PC test of where mtools-picture-qnx finds the "My vehicle" picture (src/hero_path.h; issues 29 and 30:
 * M cars keep it under ro/bmwm, the rest under ro/bmw).
 *   cc -I../src test_hero_path.c -o test_hero_path && ./test_hero_path */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <unistd.h>

#include "hero_path.h"

static int ok = 1;
static void expect(const char* what, const char* got, const char* want) {
    const int same = (!got && !want) || (got && want && !strcmp(got, want));
    printf("%-60s %s\n", what, same ? "ok" : "WRONG");
    if (!same) { ok = 0; printf("   got %s, want %s\n", got ? got : "(none)", want ? want : "(none)"); }
}

static void make_hero(const char* root, const char* brand_dir, const char* series, const char* lower) {
    char cmd[1024];
    snprintf(cmd, sizeof cmd, "mkdir -p '%s/opt/hmi/ID5/data/ro/%s/id6l/assetDB/Domains/Main/Heroes/hero_myvehicle_%s'"
             " && touch '%s/opt/hmi/ID5/data/ro/%s/id6l/assetDB/Domains/Main/Heroes/hero_myvehicle_%s/id6hero_%s.png'",
             root, brand_dir, series, root, brand_dir, series, lower);
    if (system(cmd) != 0) { puts("setup failed"); exit(2); }
}

int main(void) {
    char root[] = "/tmp/hero_path_XXXXXX";
    char target[512], cmd[600];
    if (!mkdtemp(root)) return 2;
    make_hero(root, "bmw", "F22", "f22");     /* an M240i: BMW theme */
    make_hero(root, "bmwm", "F82", "f82");    /* an M4: M theme only */
    make_hero(root, "bmw", "F30", "f30");     /* both themes have it: the car's own brand decides */
    make_hero(root, "bmwm", "F30", "f30");

    expect("BMW theme car finds ro/bmw", hero_pick(root, "00", "F22", target, sizeof target), "bmw");
    expect("M car reporting brand 00 falls back to ro/bmwm", hero_pick(root, "00", "F82", target, sizeof target), "bmwm");
    expect("the target path is the bmwm picture", strstr(target, "/ro/bmwm/") && strstr(target, "id6hero_f82.png") ? "yes" : "no", "yes");
    expect("M car with its own brand value uses ro/bmwm", hero_pick(root, "01", "F82", target, sizeof target), "bmwm");
    expect("brand 00 prefers ro/bmw when both exist", hero_pick(root, "00", "F30", target, sizeof target), "bmw");
    expect("other brand prefers ro/bmwm when both exist", hero_pick(root, "01", "F30", target, sizeof target), "bmwm");
    expect("no picture anywhere: none", hero_pick(root, "00", "G20", target, sizeof target), 0);
    expect("other brand never writes the BMW theme", hero_pick(root, "01", "F22", target, sizeof target), 0);

    {
        char ini[600], series[4] = "";
        FILE* f;
        snprintf(ini, sizeof ini, "%s/carplay.ini", root);
        f = fopen(ini, "w");
        fputs("Brand=BMW\nModel=F82\n", f);
        fclose(f);
        expect("series read from carplay.ini", hero_series(ini, series) ? series : 0, "F82");
    }
    snprintf(cmd, sizeof cmd, "rm -r '%s'", root);
    if (system(cmd) != 0) return 2;
    puts(ok ? "ALL OK" : "FAILED");
    return ok ? 0 : 1;
}
