/* Where this car's "My vehicle" picture lives (issues 29 and 30, 2026-12-12). BMW-theme cars keep it under
 * .../data/ro/bmw/..., M cars under .../data/ro/bmwm/... (DreckSoft, issue 30). The HMI_BRAND value an M car
 * reports is unknown (every pull so far shows 00), so brand 00 tries ro/bmw then ro/bmwm, and any other brand
 * tries ro/bmwm only, never the BMW theme. The first folder that has the picture wins.
 * Returns the theme folder name and fills out with the picture's path, or returns 0 if none has it. */
#ifndef MTOOLS_HERO_PATH_H
#define MTOOLS_HERO_PATH_H
#include <stdio.h>
#include <string.h>
#include <unistd.h>

#define HERO_PATH_FMT "%s/opt/hmi/ID5/data/ro/%s/id6l/assetDB/Domains/Main/Heroes/hero_myvehicle_%s/id6hero_%s.png"

static const char* hero_pick(const char* root, const char* brand, const char* series, char* out, size_t cap) {
    static const char* const bmw_first[] = {"bmw", "bmwm", 0};
    static const char* const m_only[] = {"bmwm", 0};
    const char* const* dirs = !strcmp(brand, "00") ? bmw_first : m_only;
    char lower[4];
    int i;
    for (i = 0; i < 3 && series[i]; ++i)
        lower[i] = (char)((series[i] >= 'A' && series[i] <= 'Z') ? series[i] + 32 : series[i]);
    lower[i] = 0;
    for (i = 0; dirs[i]; ++i) {
        snprintf(out, cap, HERO_PATH_FMT, root, dirs[i], series, lower);
        if (access(out, F_OK) == 0) return dirs[i];
    }
    return 0;
}
/* The car's series (F82, G30, ...) from the Model= line of iDrive's carplay.ini. Returns 1 if found. */
static int hero_series(const char* ini, char out[4]) {
    FILE* f = fopen(ini, "r");
    char line[256];
    int found = 0;
    if (!f) return 0;
    while (!found && fgets(line, sizeof line, f)) {
        if (strncmp(line, "Model=", 6) == 0 && (line[6] == 'F' || line[6] == 'G' || line[6] == 'I') &&
            line[7] >= '0' && line[7] <= '9' && line[8] >= '0' && line[8] <= '9') {
            out[0] = line[6]; out[1] = line[7]; out[2] = line[8]; out[3] = 0;
            found = 1;
        }
    }
    fclose(f);
    return found;
}
#endif
