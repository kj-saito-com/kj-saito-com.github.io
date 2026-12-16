package com.example.todo.app.todo;

import org.springframework.validation.Errors;
import org.springframework.validation.Validator;

public class TodoSearchFormValidator implements Validator {

    @Override
    public boolean supports(Class<?> clazz) {
        return TodoSearchForm.class.isAssignableFrom(clazz);
    }

    @Override
    public void validate(Object target, Errors errors) {
        if (errors.hasFieldErrors("createdFrom") || errors.hasFieldErrors("createdTo")) {
            return;
        }
        TodoSearchForm form = (TodoSearchForm) target;
        if (form.getCreatedFrom() != null && form.getCreatedTo() != null
                && form.getCreatedFrom().isAfter(form.getCreatedTo())) {
            errors.rejectValue("createdTo", "e.td.todo.8005");
        }
    }
}
