/*
rte_swcDft.h 
@author: ABDESSAMAD BENJAA
@brief: This header file contains the declaration of the swcDft_task function, which is responsible for performing the Discrete Fourier Transform (DFT) on a given input signal. The function is designed to be used in a real-time embedded system context, specifically for applications involving signal processing.
The swcDft_task function takes no parameters and returns void. 
*/
#ifndef RTE_SWCDFT_H_
#define RTE_SWCDFT_H_

#include <stdint.h>
#include "arm_math.h"
#include "swcDft.h"


/* 1. Type Definition */
typedef struct {
    float32_t *pSrcSignal;  /* Pointer to the input signal array */
    float32_t *pDstReal;    /* Pointer to the output array for the real part of the DFT result */
    float32_t *pDstImag;    /* Pointer to the output array for the imaginary part of the DFT result */
    uint32_t signalLength;  /* Length of the input signal */
} rte_swcDfft_params_t;     /* Type Name (ends in _t) */

/* 2. Variable Instance Declaration */



/* Global function declaration */
void swcDft_task(const rte_swcDfft_params_t params);


#define rte_swcDft_task swcDft_task

#endif /* RTE_SWCDFT_H_ */