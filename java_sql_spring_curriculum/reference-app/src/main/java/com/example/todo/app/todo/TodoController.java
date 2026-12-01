package com.example.todo.app.todo;

import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.data.web.PageableDefault;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.validation.BindingResult;
import org.springframework.validation.annotation.Validated;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.servlet.mvc.support.RedirectAttributes;
import org.terasoluna.gfw.common.exception.BusinessException;
import org.terasoluna.gfw.common.message.ResultMessages;

import com.example.todo.domain.model.Todo;
import com.example.todo.domain.repository.todo.TodoCriteria;
import com.example.todo.domain.service.todo.TodoService;
import com.example.todo.domain.service.userdetails.TodoUserDetails;

@Controller
@RequestMapping("todo")
public class TodoController {

    private final TodoService todoService;

    public TodoController(TodoService todoService) {
        this.todoService = todoService;
    }

    @GetMapping("list")
    public String list(@AuthenticationPrincipal TodoUserDetails userDetails,
            TodoSearchForm todoSearchForm, @PageableDefault(size = 10) Pageable pageable,
            Model model) {
        TodoCriteria criteria = new TodoCriteria();
        criteria.setAccountId(accountIdOf(userDetails));
        criteria.setTitle(todoSearchForm.getTitle());
        criteria.setCompleted(todoSearchForm.getCompleted());

        Page<Todo> page = todoService.findPage(criteria, pageable);
        model.addAttribute("page", page);
        return "todo/list";
    }

    @GetMapping("create")
    public String createForm(TodoForm todoForm) {
        return "todo/form";
    }

    @PostMapping("create")
    public String create(@AuthenticationPrincipal TodoUserDetails userDetails,
            @Validated TodoForm todoForm, BindingResult bindingResult, Model model,
            RedirectAttributes redirectAttributes) {
        if (bindingResult.hasErrors()) {
            return "todo/form";
        }

        Todo todo = new Todo();
        todo.setAccountId(accountIdOf(userDetails));
        todo.setTitle(todoForm.getTitle());
        todo.setDescription(todoForm.getDescription());
        try {
            todoService.create(todo);
        } catch (BusinessException e) {
            // 業務エラー（未完了5件まで）は、入力画面にメッセージを出して戻す
            model.addAttribute(e.getResultMessages());
            return "todo/form";
        }

        redirectAttributes.addFlashAttribute(ResultMessages.success().add("i.td.todo.0001"));
        return "redirect:/todo/list";
    }

    @GetMapping("{todoId}/update")
    public String updateForm(@AuthenticationPrincipal TodoUserDetails userDetails,
            @PathVariable("todoId") Long todoId, Model model) {
        Todo todo = todoService.findOne(todoId, accountIdOf(userDetails));

        TodoForm todoForm = new TodoForm();
        todoForm.setTitle(todo.getTitle());
        todoForm.setDescription(todo.getDescription());
        todoForm.setVersion(todo.getVersion());
        model.addAttribute(todoForm);
        model.addAttribute("todoId", todoId);
        return "todo/form";
    }

    @PostMapping("{todoId}/update")
    public String update(@AuthenticationPrincipal TodoUserDetails userDetails,
            @PathVariable("todoId") Long todoId, @Validated TodoForm todoForm,
            BindingResult bindingResult, Model model, RedirectAttributes redirectAttributes) {
        model.addAttribute("todoId", todoId);
        if (bindingResult.hasErrors()) {
            return "todo/form";
        }

        Todo todo = new Todo();
        todo.setTodoId(todoId);
        todo.setAccountId(accountIdOf(userDetails));
        todo.setTitle(todoForm.getTitle());
        todo.setDescription(todoForm.getDescription());
        todo.setVersion(todoForm.getVersion() == null ? 0 : todoForm.getVersion());
        try {
            todoService.update(todo);
        } catch (BusinessException e) {
            model.addAttribute(e.getResultMessages());
            return "todo/form";
        }

        redirectAttributes.addFlashAttribute(ResultMessages.success().add("i.td.todo.0002"));
        return "redirect:/todo/list";
    }

    @PostMapping("{todoId}/complete")
    public String complete(@AuthenticationPrincipal TodoUserDetails userDetails,
            @PathVariable("todoId") Long todoId, RedirectAttributes redirectAttributes) {
        try {
            todoService.complete(todoId, accountIdOf(userDetails));
            redirectAttributes.addFlashAttribute(ResultMessages.success().add("i.td.todo.0003"));
        } catch (BusinessException e) {
            redirectAttributes.addFlashAttribute(e.getResultMessages());
        }
        return "redirect:/todo/list";
    }

    @PostMapping("{todoId}/reopen")
    public String reopen(@AuthenticationPrincipal TodoUserDetails userDetails,
            @PathVariable("todoId") Long todoId, RedirectAttributes redirectAttributes) {
        try {
            todoService.reopen(todoId, accountIdOf(userDetails));
            redirectAttributes.addFlashAttribute(ResultMessages.success().add("i.td.todo.0004"));
        } catch (BusinessException e) {
            redirectAttributes.addFlashAttribute(e.getResultMessages());
        }
        return "redirect:/todo/list";
    }

    @PostMapping("{todoId}/delete")
    public String delete(@AuthenticationPrincipal TodoUserDetails userDetails,
            @PathVariable("todoId") Long todoId, RedirectAttributes redirectAttributes) {
        todoService.delete(todoId, accountIdOf(userDetails));
        redirectAttributes.addFlashAttribute(ResultMessages.success().add("i.td.todo.0005"));
        return "redirect:/todo/list";
    }

    private Long accountIdOf(TodoUserDetails userDetails) {
        return userDetails.getAccount().getAccountId();
    }
}
