package com.example.objmem.day6;

import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

/**
 * Spring の DI コンテナに、部品の作り方を教える設定。
 */
@Configuration
public class AppConfig {

    @Bean
    public SalesTable salesTable() {
        return new SalesTable();
    }

    @Bean
    public CsvDownload csvDownload(SalesTable salesTable) {
        return new CsvDownload(salesTable);
    }
}
