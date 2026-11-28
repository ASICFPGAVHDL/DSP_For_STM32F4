#include "rte_swcDft.h"
#include "swcDft.h"
#include "arm_math.h"
#include "signals.h"
#include "stm32f4xx.h"

void swcDft_task(const rte_swcDfft_params_t params)
{


    const uint32_t N = params.signalLength;
    const uint32_t half_N = N / 2U;

    /* 1. Remise à zéro limitée à N/2 (160 éléments) pour éviter tout débordement RAM */
    for (uint32_t i = 0U; i < half_N; i++) {
        params.pDstReal[i] = 0.0f;
        params.pDstImag[i] = 0.0f;
    }

    /* 2. Calcul de la DFT en simple précision (FPU Cortex-M4) sans double accumulation */
    for (uint32_t k = 0U; k < half_N; k++) {
        float32_t sumReal = 0.0f;
        float32_t sumImag = 0.0f;

        for (uint32_t n = 0U; n < N; n++) {
            const float32_t angle = (2.0f * PI * (float32_t)k * (float32_t)n) / (float32_t)N;
            sumReal += params.pSrcSignal[n] * cos(angle);
            sumImag += params.pSrcSignal[n] * sin(angle);
        }

        params.pDstReal[k] = sumReal;
        params.pDstImag[k] = sumImag;
    }
}