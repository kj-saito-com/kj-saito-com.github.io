package com.example.basics.task;

import java.util.List;

import org.springframework.stereotype.Repository;

/**
 * TaskRepository の実装。練習なので、データベースではなくプログラムの中にデータを持つ。
 * @Repository を付けると、DIコンテナがこのクラスのオブジェクト（Bean）を作って管理する。
 */
@Repository
public class InMemoryTaskRepository implements TaskRepository {

    @Override
    public List<String> findUnfinishedTitles() {
        return List.of("牛乳を買う", "報告書を書く", "部屋を掃除する");
    }
}
