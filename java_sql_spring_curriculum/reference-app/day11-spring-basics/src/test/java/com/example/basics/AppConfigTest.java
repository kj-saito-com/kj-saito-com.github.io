package com.example.basics;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;
import org.springframework.aop.support.AopUtils;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.test.context.junit.jupiter.SpringJUnitConfig;

import com.example.basics.task.TaskService;

/**
 * DIコンテナを起動して、Bean が組み立てられていることを確かめるテスト。
 */
@SpringJUnitConfig(AppConfig.class)
class AppConfigTest {

    @Autowired
    TaskService taskService;

    @Test
    void TaskServiceにInMemoryTaskRepositoryが渡されている() {
        assertEquals("未完了のタスクは 3 件です", taskService.summary());
    }

    @Test
    void TaskServiceはAOPの代理のクラスになっている() {
        assertTrue(AopUtils.isAopProxy(taskService));
    }
}
