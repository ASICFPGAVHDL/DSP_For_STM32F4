#include "swcConv1D.h"
#include <vector>
#include <algorithm>

// Your original C++ function
static std::vector<float> conv1D_cpp(const std::vector<float>& x, const std::vector<float>& h)
{
    if (x.empty() || h.empty()) return {};
    std::vector<float> y(x.size() + h.size() - 1, 0.0f);

    for (std::size_t n = 0; n < y.size(); ++n) {
        const std::size_t kMin = (n >= x.size()) ? n - x.size() + 1 : 0;
        const std::size_t kMax = std::min(n, h.size() - 1);
        for (std::size_t k = kMin; k <= kMax; ++k)
            y[n] += h[k] * x[n - k];
    }
    return y;
}

// C Wrapper Function Implementation
extern "C" void conv1D_c(const float* x, size_t x_len,
                          const float* h, size_t h_len,
                          float* y)
{
    if (!x || !h || !y || x_len == 0 || h_len == 0) return;

    // 1. Convert C pointers to std::vector
    std::vector<float> vec_x(x, x + x_len);
    std::vector<float> vec_h(h, h + h_len);

    // 2. Call the C++ logic
    std::vector<float> vec_y = conv1D_cpp(vec_x, vec_h);

    // 3. Copy output back to the C output buffer
    for (size_t i = 0; i < vec_y.size(); ++i) {
        y[i] = vec_y[i];
    }
}