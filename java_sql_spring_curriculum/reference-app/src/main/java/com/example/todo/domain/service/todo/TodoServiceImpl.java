package com.example.todo.domain.service.todo;

import java.time.LocalDateTime;
import java.util.List;

import org.springframework.data.domain.Page;
import org.springframework.data.domain.PageImpl;
import org.springframework.data.domain.Pageable;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.terasoluna.gfw.common.exception.BusinessException;
import org.terasoluna.gfw.common.exception.ResourceNotFoundException;
import org.terasoluna.gfw.common.message.ResultMessages;
import org.terasoluna.gfw.common.time.ClockFactory;

import com.example.todo.domain.model.Todo;
import com.example.todo.domain.repository.account.AccountRepository;
import com.example.todo.domain.repository.todo.TodoCriteria;
import com.example.todo.domain.repository.todo.TodoRepository;

@Service
@Transactional
public class TodoServiceImpl implements TodoService {

    /** 業務ルール R02：未完了のToDoの上限。 */
    static final long MAX_UNFINISHED_COUNT = 5;

    private final TodoRepository todoRepository;

    private final AccountRepository accountRepository;

    private final ClockFactory clockFactory;

    public TodoServiceImpl(TodoRepository todoRepository, AccountRepository accountRepository,
            ClockFactory clockFactory) {
        this.todoRepository = todoRepository;
        this.accountRepository = accountRepository;
        this.clockFactory = clockFactory;
    }

    @Override
    @Transactional(readOnly = true)
    public Page<Todo> findPage(TodoCriteria criteria, Pageable pageable) {
        long total = todoRepository.countByCriteria(criteria);
        List<Todo> todos = total == 0 ? List.of()
                : todoRepository.findPageByCriteria(criteria, pageable);
        return new PageImpl<>(todos, pageable, total);
    }

    @Override
    @Transactional(readOnly = true)
    public Todo findOne(Long todoId, Long accountId) {
        // 他人のToDoのときも「見つからない」と同じ扱いにする（他人のToDoがあることを教えない）
        return todoRepository.findById(todoId)
                .filter(todo -> todo.isOwnedBy(accountId))
                .orElseThrow(() -> new ResourceNotFoundException(
                        ResultMessages.error().add("e.td.todo.5001", todoId)));
    }

    @Override
    public Todo create(Todo todo) {
        checkUnfinishedLimit(todo.getAccountId());

        LocalDateTime now = now();
        todo.setCompleted(false);
        todo.setCompletedAt(null);
        todo.setCreatedAt(now);
        todo.setUpdatedAt(now);
        todo.setVersion(1);
        todoRepository.create(todo);
        return todo;
    }

    @Override
    public Todo update(Todo todo) {
        Todo current = findOne(todo.getTodoId(), todo.getAccountId());
        current.setTitle(todo.getTitle());
        current.setDescription(todo.getDescription());
        // version は画面から受け取った値を使う（画面を開いたあとに誰かが更新していたら、ここで食い違う）
        current.setVersion(todo.getVersion());
        return save(current);
    }

    @Override
    public Todo complete(Long todoId, Long accountId) {
        Todo todo = findOne(todoId, accountId);
        if (todo.isCompleted()) {
            throw new BusinessException(ResultMessages.error().add("e.td.todo.8002"));
        }
        todo.setCompleted(true);
        todo.setCompletedAt(now());
        return save(todo);
    }

    @Override
    public Todo reopen(Long todoId, Long accountId) {
        Todo todo = findOne(todoId, accountId);
        if (!todo.isCompleted()) {
            throw new BusinessException(ResultMessages.error().add("e.td.todo.8003"));
        }
        checkUnfinishedLimit(accountId);
        todo.setCompleted(false);
        todo.setCompletedAt(null);
        return save(todo);
    }

    @Override
    public void delete(Long todoId, Long accountId) {
        Todo todo = findOne(todoId, accountId);
        todoRepository.delete(todo.getTodoId());
    }

    /**
     * 業務ルール R02 のチェック。
     * 件数を数える前にアカウント行をロックして、同じアカウントの処理が同時に進まないようにする。
     */
    private void checkUnfinishedLimit(Long accountId) {
        accountRepository.findByIdForUpdate(accountId)
                .orElseThrow(() -> new IllegalStateException("account not found: " + accountId));
        long unfinished = todoRepository.countByAccountIdAndCompleted(accountId, false);
        if (unfinished >= MAX_UNFINISHED_COUNT) {
            throw new BusinessException(
                    ResultMessages.error().add("e.td.todo.8001", MAX_UNFINISHED_COUNT));
        }
    }

    /** 更新して、楽観ロックに失敗したら業務エラーにする（R04）。 */
    private Todo save(Todo todo) {
        todo.setUpdatedAt(now());
        if (!todoRepository.update(todo)) {
            throw new BusinessException(ResultMessages.error().add("e.td.todo.8004"));
        }
        todo.setVersion(todo.getVersion() + 1);
        return todo;
    }

    private LocalDateTime now() {
        return LocalDateTime.now(clockFactory.tick());
    }
}
