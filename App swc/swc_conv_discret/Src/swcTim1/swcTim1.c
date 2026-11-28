#include "swcTim1.h"


volatile uint8_t flag_10ms = 0;
void TIM2_Init(void) {
    RCC->APB1ENR |= RCC_APB1ENR_TIM2EN;  // Enable TIM2 clock

    TIM2->PSC = 8400 - 1;                // 84MHz / 8400 = 10 kHz
    TIM2->ARR = 100 - 1;                 // 100 ticks * 0.1ms = 10 ms
    TIM2->DIER |= TIM_DIER_UIE;          // Enable Update Interrupt
    TIM2->CR1 |= TIM_CR1_CEN;            // Start Timer

    NVIC_EnableIRQ(TIM2_IRQn);           // Enable TIM2 Interrupt in NVIC
}

void TIM2_IRQHandler(void) {
    if (TIM2->SR & TIM_SR_UIF) {
        TIM2->SR &= ~TIM_SR_UIF;         // Clear interrupt flag
        flag_10ms = 1;                   // Trigger flag for main loop
    }
}