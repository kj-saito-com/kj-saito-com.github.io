package com.example.basics;

import org.springframework.context.annotation.ComponentScan;
import org.springframework.context.annotation.Configuration;
import org.springframework.context.annotation.EnableAspectJAutoProxy;

/**
 * DIコンテナの設定。
 * @ComponentScan：このクラスのパッケージ（com.example.basics）とその下から、
 *                 @Component・@Service・@Repository などが付いたクラスを探して Bean にする。
 * @EnableAspectJAutoProxy：@Aspect が付いた Bean を使えるようにする。
 */
@Configuration
@ComponentScan
@EnableAspectJAutoProxy
public class AppConfig {
}
