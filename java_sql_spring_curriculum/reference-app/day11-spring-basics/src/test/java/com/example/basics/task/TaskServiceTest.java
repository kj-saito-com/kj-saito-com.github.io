package com.example.basics.task;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;

import org.junit.jupiter.api.Test;

/**
 * TaskService のテスト。DIコンテナを使わず、テスト用の TaskRepository を渡して確かめる。
 * 部品をコンストラクタで受け取る形にしておくと、このように差し替えて試せる。
 */
class TaskServiceTest {

    @Test
    void 未完了のタスクの件数を返す() {
        // テスト用の TaskRepository（ラムダ式で書ける。TaskRepository のメソッドが1つだけなので）
        TaskRepository fakeRepository = () -> List.of("A", "B");
        TaskService taskService = new TaskService(fakeRepository);

        assertEquals("未完了のタスクは 2 件です", taskService.summary());
    }

    @Test
    void タスクがないときは0件() {
        TaskService taskService = new TaskService(() -> List.of());

        assertEquals("未完了のタスクは 0 件です", taskService.summary());
    }
}
