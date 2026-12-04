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

    // TODO: 演習2 CsvDownload に合わせて、下の2つを直す
    @Bean
    public CsvBuilder csvBuilder() {
        return new CsvBuilder();
    }

    @Bean
    public CsvDownload csvDownload(SalesTable salesTable, CsvBuilder csvBuilder) {
        return new CsvDownload(salesTable, csvBuilder);
    }
}
