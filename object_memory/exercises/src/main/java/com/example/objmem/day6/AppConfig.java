package com.example.objmem.day6;

import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

/**
 * Spring の DI コンテナに、部品の作り方を教える設定（このファイルは変更しない）。
 */
@Configuration
public class AppConfig {

    @Bean
    public InquiryService inquiryService() {
        return new InquiryService();
    }
}
