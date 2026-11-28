#ifndef __SWCTIM1_H
#define __SWCTIM1_H 
#include "stm32f4xx.h"
#include "stdint.h"

    

    void TIM2_Init(void);
    void TIM2_IRQHandler(void);
    extern volatile uint8_t flag_10ms;
#endif

