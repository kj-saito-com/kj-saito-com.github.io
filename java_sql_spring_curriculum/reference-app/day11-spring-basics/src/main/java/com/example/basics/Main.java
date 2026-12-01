package com.example.basics;

import org.springframework.context.annotation.AnnotationConfigApplicationContext;

import com.example.basics.task.TaskService;

/**
 * DIコンテナを起動して、TaskService を取り出して使う。
 */
public class Main {

    public static void main(String[] args) {
        // try-with-resources：最後に DIコンテナを閉じる（Day4 で学んだ書き方）
        try (AnnotationConfigApplicationContext context = new AnnotationConfigApplicationContext(AppConfig.class)) {
            TaskService taskService = context.getBean(TaskService.class);
            System.out.println(taskService.summary());
            // 実際に使われているクラスを表示する（AOP のための「代理のクラス」になっている）
            System.out.println("TaskService の実際のクラス: " + taskService.getClass().getName());
        }
    }
}
