/*
 * uart.c
 *
 *  Created on: Dec 22, 2024
 *      Author: ABDESSAMAD BENJAA
 */

#include "uart.h"


#define GPIOAENR		(1U<<0)
#define CR1_TE			(1U<<3)
#define CR1_UEN			(1U<<13)
#define SR_TXE			(1U<<7)



#define SYS_FREQ		16000000
#define APB1_CLK		SYS_FREQ
#define UART_BAUDRATE	115200


static uint16_t compute_uart_bd(uint32_t periph_clk, uint32_t bauderate);
static void uart2_set_baudrate(uint32_t periph_clk, uint32_t bauderate);
void uart2_tx_init(void);
void uart2_write(int ch);

int __io_putchar(int ch){
	uart2_write(ch);
	return ch;
}

void uart2_tx_init(void)
{
	/******Configure UART GPIO pin**********/
	/* 1 - Set GPIO A to alternate function */
	RCC->AHB1ENR |= GPIOAENR;

	GPIOA->MODER &=~(1U<<4);
	GPIOA->MODER |=(1U<<5);

	/*Set PA2 alternate function type to UART_TX (AF07)*/
	GPIOA->AFR[0] |= (1U<<8);
	GPIOA->AFR[0] |= (1U<<9);
	GPIOA->AFR[0] |= (1U<<10);
	GPIOA->AFR[0] &= ~(1U<<11);

	/* 2 - Enable clock for the USART2 */
	RCC->APB1ENR |= (1U<<17);
	/* 3 - Configure the baud rate */
	uart2_set_baudrate(APB1_CLK, UART_BAUDRATE);
	//USART2->BRR = 0x683;
	/* 4 - Configure the transfer direction */
	USART2->CR1 = CR1_TE;
	/* 5 - Enable the UART module */
	USART2->CR1 |= CR1_UEN;
}

void uart2_write(int ch){
	/*Make sure the register transmit data is empty --> check Status register of USART2 */
	while(!(USART2->SR &  SR_TXE)){}
	/*Write to transmit register*/
	USART2->DR = (ch &0xFF);
}

static void uart2_set_baudrate(uint32_t periph_clk, uint32_t bauderate)
{
	USART2->BRR = compute_uart_bd(periph_clk, bauderate);
}

static uint16_t compute_uart_bd(uint32_t periph_clk, uint32_t bauderate)
{
	return ((periph_clk)/bauderate);
}
