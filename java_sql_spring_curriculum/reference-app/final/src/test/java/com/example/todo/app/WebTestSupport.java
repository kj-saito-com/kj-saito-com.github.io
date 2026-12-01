package com.example.todo.app;

import static org.springframework.security.test.web.servlet.setup.SecurityMockMvcConfigurers.springSecurity;

import org.junit.jupiter.api.BeforeEach;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.test.context.junit.jupiter.web.SpringJUnitWebConfig;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.setup.MockMvcBuilders;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.context.WebApplicationContext;

import com.example.todo.config.app.ApplicationContextConfig;
import com.example.todo.config.web.SpringMvcConfig;
import com.example.todo.config.web.SpringSecurityConfig;

/**
 * Controller のテストの共通部分。
 * アプリと同じ設定（Spring MVC・Spring Security・DB）で動かし、MockMvc で画面からの操作をまねる。
 * テストごとにトランザクションをロールバックするので、データベースの中身は変わらない。
 */
@SpringJUnitWebConfig(classes = {ApplicationContextConfig.class, SpringSecurityConfig.class,
        SpringMvcConfig.class})
@Transactional
public abstract class WebTestSupport {

    @Autowired
    protected WebApplicationContext context;

    protected MockMvc mockMvc;

    @BeforeEach
    void setUpMockMvc() {
        mockMvc = MockMvcBuilders.webAppContextSetup(context).apply(springSecurity()).build();
    }
}
