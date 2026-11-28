#ifndef SWC_CONV1D_H
#define SWC_CONV1D_H

#include <stddef.h>

#ifdef __cplusplus
extern "C" {
#endif

// C interface to call the C++ convolution logic
void conv1D_c(const float* x, size_t x_len,
              const float* h, size_t h_len,
              float* y);

#ifdef __cplusplus
}
#endif

#endif /* SWC_CONV1D_H */