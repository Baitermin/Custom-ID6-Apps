/* Host only. Read a staged map and one or more local pack/archive paths.
 * Exercise the production app recolour and ownership checks entirely in RAM. */
#include <stdio.h>
#include "../src/accent_apps.h"

static unsigned char *read_bytes(const char *path, long *size) {
    FILE *f = fopen(path, "rb");
    unsigned char *data;
    if (!f || fseek(f, 0, SEEK_END) || (*size = ftell(f)) <= 0 ||
        *size > 32*1024*1024 || fseek(f, 0, SEEK_SET)) exit(2);
    data = malloc(*size);
    if (!data || fread(data, 1, *size, f) != (size_t)*size) exit(2);
    fclose(f);
    return data;
}

static int exercise(const acc_map *m, int i, unsigned char *src, long n, const acc_target *t) {
    long len = n, changed = 0;
    unsigned char *out;
    int ok;
    if (strstr(m->files[i].file, ".pak")) {
        out = malloc(n);
        if (!out) return 0;
        memcpy(out, src, n);
        changed = acc_pak_recolour(out, n, m, i, t);
        ok = changed > 0 && memcmp(src, out, n) && acc_pak_ours(src, n, out, n, m, i);
        out[0] ^= 1;
        ok = ok && !acc_pak_ours(src, n, out, n, m, i);
    } else {
        out = acc_zip_recolour(src, n, m, i, t, &len, &changed);
        if (out) printf("%s %ld -> %ld bytes\n", m->files[i].file, n, len);
        ok = out && changed > 0 && (len != n || memcmp(src, out, n))
             && acc_zip_check(src, n, out, len, m, i) && !acc_zip_check(src, n, out, len-1, m, i);
    }
    if (ok && len != n && len > 950 * 1024) {
        fprintf(stderr, "%s exceeds the generator budget after recolour (%ld bytes)\n", m->files[i].file, len);
        free(out);
        return 2;
    }
    free(out);
    return ok;
}

int main(int argc, char **argv) {
    long n;
    unsigned char *data;
    acc_target t;
    acc_map m;
    int i, j, result, failed = 0;
    if (argc < 4 || !acc_parse_target(argv[2], &t)) return 2;
    data = read_bytes(argv[1], &n);
    if (!acc_map_parse((const char *)data, n, &m)) return 2;
    free(data);
    for (j = 3; j < argc; ++j) {
        char sha[65];
        data = read_bytes(argv[j], &n);
        acc_sha256_hex(data, n, sha);
        for (i = 0; i < m.nfiles && strcmp(sha, m.files[i].sha); ++i) {}
        result = i == m.nfiles ? 0 : exercise(&m, i, data, n, &t);
        if (!result) {
            fprintf(stderr, "Hash or colour ownership failure: %s\n", argv[j]);
            failed = 1;
        }
        if (result == 2) failed = 1;
        free(data);
    }
    printf("%s checked %d files\n", argv[2], argc-3);
    acc_map_free(&m);
    return failed;
}
