package com.example.basics.task;

import java.util.List;

import org.springframework.stereotype.Service;

/**
 * タスクの業務処理。
 * 使う部品（TaskRepository）を自分で new せず、コンストラクタで受け取る（コンストラクタインジェクション）。
 */
@Service
public class TaskService {

    private final TaskRepository taskRepository;

    // コンストラクタが1つだけなら、DIコンテナは引数に合う Bean を自動で渡す（@Autowired を書かなくてよい）
    public TaskService(TaskRepository taskRepository) {
        this.taskRepository = taskRepository;
    }

    /** 未完了のタスクの件数を文章で返す。 */
    public String summary() {
        List<String> titles = taskRepository.findUnfinishedTitles();
        return "未完了のタスクは " + titles.size() + " 件です";
    }
}
