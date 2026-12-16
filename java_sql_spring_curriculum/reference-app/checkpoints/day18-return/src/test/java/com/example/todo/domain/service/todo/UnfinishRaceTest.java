package com.example.todo.domain.service.todo;

import org.junit.jupiter.api.Test;

class UnfinishRaceTest extends RaceFixture {
    @Test
    void 作成と未完了に戻す操作が重なっても5件まで_B01() throws Exception {
        race(() -> service.unfinish(finishedId, user));
    }
}
