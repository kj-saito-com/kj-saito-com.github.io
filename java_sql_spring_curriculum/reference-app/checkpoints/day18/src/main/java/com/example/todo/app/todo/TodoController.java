package com.example.todo.app.todo;

import java.util.List;

import jakarta.validation.groups.Default;

import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.validation.BindingResult;
import org.springframework.validation.annotation.Validated;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.ModelAttribute;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.servlet.mvc.support.RedirectAttributes;
import org.terasoluna.gfw.common.exception.BusinessException;
import org.terasoluna.gfw.common.message.ResultMessages;

import com.example.todo.app.todo.TodoForm.TodoCreate;
import com.example.todo.app.todo.TodoForm.TodoDelete;
import com.example.todo.app.todo.TodoForm.TodoFinish;
import com.example.todo.app.todo.TodoForm.TodoUnfinish;
import com.example.todo.app.todo.TodoForm.TodoUpdate;
import com.example.todo.domain.model.Todo;
import com.example.todo.domain.service.todo.TodoService;
import com.example.todo.domain.service.userdetails.AccountUserDetails;

@Controller
@RequestMapping("todo")
public class TodoController {

    private final TodoService todoService;

    private final TodoMapper beanMapper;

    public TodoController(TodoService todoService, TodoMapper beanMapper) {
        this.todoService = todoService;
        this.beanMapper = beanMapper;
    }

    /** 画面の入力欄で使う Form を用意する。 */
    @ModelAttribute
    public TodoForm setUpForm() {
        return new TodoForm();
    }

    /** Day17：ログイン中のユーザーのToDoだけを表示する。 */
    @GetMapping("list")
    public String list(@AuthenticationPrincipal AccountUserDetails userDetails, Model model) {
        List<Todo> todos = todoService.findAll(userDetails.getUsername());
        model.addAttribute("todos", todos);
        return "todo/list";
    }

    /** 作成・完了・削除でエラーになったときに、一覧を表示し直す。 */
    private String showListAgain(AccountUserDetails userDetails, Model model) {
        return list(userDetails, model);
    }

    @PostMapping("create")
    public String create(@AuthenticationPrincipal AccountUserDetails userDetails,
            @Validated({ Default.class, TodoCreate.class }) TodoForm todoForm,
            BindingResult bindingResult, Model model, RedirectAttributes attributes) {
        if (bindingResult.hasErrors()) {
            return showListAgain(userDetails, model);
        }

        Todo todo = beanMapper.map(todoForm);
        todo.setUsername(userDetails.getUsername());
        try {
            todoService.create(todo);
        } catch (BusinessException e) {
            model.addAttribute(e.getResultMessages());
            return showListAgain(userDetails, model);
        }

        attributes.addFlashAttribute(ResultMessages.success().add("i.td.todo.0001"));
        return "redirect:/todo/list";
    }

    @PostMapping("finish")
    public String finish(@AuthenticationPrincipal AccountUserDetails userDetails,
            @Validated({ Default.class, TodoFinish.class }) TodoForm form,
            BindingResult bindingResult, Model model, RedirectAttributes attributes) {
        if (bindingResult.hasErrors()) {
            return showListAgain(userDetails, model);
        }

        try {
            todoService.finish(form.getTodoId(), userDetails.getUsername());
        } catch (BusinessException e) {
            model.addAttribute(e.getResultMessages());
            return showListAgain(userDetails, model);
        }

        attributes.addFlashAttribute(ResultMessages.success().add("i.td.todo.0002"));
        return "redirect:/todo/list";
    }

    @PostMapping("delete")
    public String delete(@AuthenticationPrincipal AccountUserDetails userDetails,
            @Validated({ Default.class, TodoDelete.class }) TodoForm form,
            BindingResult bindingResult, Model model, RedirectAttributes attributes) {
        if (bindingResult.hasErrors()) {
            return showListAgain(userDetails, model);
        }

        todoService.delete(form.getTodoId(), userDetails.getUsername());

        attributes.addFlashAttribute(ResultMessages.success().add("i.td.todo.0003"));
        return "redirect:/todo/list";
    }

    /** Day18：更新画面を表示する。 */
    @GetMapping("updateForm")
    public String updateForm(@AuthenticationPrincipal AccountUserDetails userDetails,
            @RequestParam("todoId") String todoId, Model model) {
        Todo todo = todoService.findOne(todoId, userDetails.getUsername());

        TodoForm todoForm = new TodoForm();
        todoForm.setTodoId(todo.getTodoId());
        todoForm.setTodoTitle(todo.getTodoTitle());
        todoForm.setTodoDescription(todo.getTodoDescription());
        todoForm.setVersion(todo.getVersion());
        model.addAttribute(todoForm);
        return "todo/updateForm";
    }

    /** Day18：ToDoを更新する。 */
    @PostMapping("update")
    public String update(@AuthenticationPrincipal AccountUserDetails userDetails,
            @Validated({ Default.class, TodoUpdate.class }) TodoForm todoForm,
            BindingResult bindingResult, Model model, RedirectAttributes attributes) {
        if (bindingResult.hasErrors()) {
            return "todo/updateForm";
        }

        Todo todo = beanMapper.map(todoForm);
        todo.setUsername(userDetails.getUsername());
        try {
            todoService.update(todo);
        } catch (BusinessException e) {
            model.addAttribute(e.getResultMessages());
            return "todo/updateForm";
        }

        attributes.addFlashAttribute(ResultMessages.success().add("i.td.todo.0004"));
        return "redirect:/todo/list";
    }

    /** Day18：未完了に戻す。 */
    @PostMapping("unfinish")
    public String unfinish(@AuthenticationPrincipal AccountUserDetails userDetails,
            @Validated({ Default.class, TodoUnfinish.class }) TodoForm form,
            BindingResult bindingResult, Model model, RedirectAttributes attributes) {
        if (bindingResult.hasErrors()) {
            return showListAgain(userDetails, model);
        }

        try {
            todoService.unfinish(form.getTodoId(), userDetails.getUsername());
        } catch (BusinessException e) {
            model.addAttribute(e.getResultMessages());
            return showListAgain(userDetails, model);
        }

        attributes.addFlashAttribute(ResultMessages.success().add("i.td.todo.0005"));
        return "redirect:/todo/list";
    }
}
