#include "tinyasr.h"
#include <stdio.h>
void drain(tinyasr_file *f) {
  const char *s;
  while ((s = tinyasr_file_next(f)))
    puts(s);
}
int main(int argc, char **argv) {
  if (argc != 3)
    return 2;
  char err[512] = {0};
  tinyasr_models *m = tinyasr_load_file(argv[1], argv[2], err, sizeof err);
  if (!m) {
    fprintf(stderr, "%s", err);
    return 1;
  }
  tinyasr_set_threads(m, 4);
  tinyasr_file *f = tinyasr_file_new(m, "en", 4, err, sizeof err);
  if (!f) {
    fprintf(stderr, "%s", err);
    return 1;
  }
  float buf[16000];
  size_t n;
  while ((n = fread(buf, sizeof(float), 16000, stdin))) {
    tinyasr_file_push(f, buf, n);
    drain(f);
  }
  tinyasr_file_finish(f);
  drain(f);
  tinyasr_file_free(f);
  tinyasr_free(m);
}
