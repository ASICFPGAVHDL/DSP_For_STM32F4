#include <stdio.h>
#include <stdint.h>
#include "swcConv1D.h"
#include "signals.h"
#include "uart.h"
#include "swcDft.h"
#include "swcTim1.h"
#include "stm32f4xx.h"
#define CONST_1     1

/* Global variables */
extern float gate_functiom[GATE_FUNCT_LEN];
extern float32_t inputSignal_f32_1kHz_15kHz[KHZ1_15_SIG_LEN];
float gY[KHZ1_15_SIG_LEN + KHZ1_15_SIG_LEN - CONST_1];

/* Timer 10ms flag declared in swcTim1.h */
extern volatile uint8_t flag_10ms;

/* Declare struct instance in global/static memory to avoid stack overhead */

static     float32_t input_real[GATE_FUNCT_LEN/2];
static     float32_t input_imag[GATE_FUNCT_LEN/2];
static     rte_swcDfft_params_t dft_params = {
	.pSrcSignal = (float32_t*) gate_functiom,
	.pDstReal = (float32_t*) input_real,
	.pDstImag = (float32_t*) input_imag,
	.signalLength = (uint32_t) GATE_FUNCT_LEN
};

/* Function prototypes */
static void fpu_Enable(void);
static void Pesudo_delay(uint32_t delay);
void get_dft_magnitude();
void calcDftSign(float32_t* signal_src_sample,
				 float32_t* signal_des_real_arr,
				 float32_t* signal_des_imag_array,
				 uint32_t sig_length);
static void fpu_Enable(void)
{
    /* Enable CP10 and CP11 Full Access for hardware FPU */
    SCB->CPACR |= (0xFU << 20);
}

static void Pesudo_delay(uint32_t delay)
{
    for(volatile uint32_t i = 0; i < delay; i++);
}


void calcDftSign(float32_t* signal_src_sample,
				 float32_t* signal_des_real_arr,
				 float32_t* signal_des_imag_array,
				 uint32_t sig_length)
{
					/* Clear output buffer*/
					for(uint32_t j = 0; j < sig_length; j++)
					{
						signal_des_real_arr[j] = 0;
						signal_des_imag_array[j] = 0;
					}

					/*Compute DFT */
					for (uint32_t k = 0; k < sig_length/2; k++)
					{
						for(uint32_t n = 0; n < sig_length; n++)
						{
							signal_des_real_arr[k] = signal_des_real_arr[k] + (signal_src_sample[n] * cos(2*PI*k*n/sig_length));
							signal_des_imag_array[k] = signal_des_imag_array[k] + (signal_src_sample[n] * sin(2*PI*k*n/sig_length));
						}
					}

}

/* **** DFT Magnitude **** */
void get_dft_magnitude()
{
	uint8_t k=0;
	for(k = 0; k < GATE_FUNCT_LEN/2; k++)
		{
			input_real[k] = fabs(input_real[k]);
			//dft_params.pDstReal[k] = fabs(dft_params.pDstReal[k]);
			//printf("%f\r\n", dft_params.pDstReal[k] );
			printf("%f\r\n", input_real[k]);
			Pesudo_delay(9000);
		}
}
int Ostask(void)
{
    /* Sized to match full input signal length N to prevent overflow */


    /* Initialization */
    uart2_tx_init();
    fpu_Enable();

	/*calcDftSign(
		(float32_t*) gate_functiom,
		(float32_t*) input_real,
		(float32_t*) input_imag,
		(uint32_t) GATE_FUNCT_LEN
		);*/
	dft_params.pSrcSignal = (float32_t*) gate_functiom;
	dft_params.signalLength = (uint32_t) GATE_FUNCT_LEN;

	rte_swcDft_task(dft_params);
    
    for(;;)
    {
        get_dft_magnitude();
    }


}