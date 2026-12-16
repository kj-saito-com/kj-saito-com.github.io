package com.example.todo.app.account;

import org.springframework.stereotype.Component;
import org.springframework.validation.Errors;
import org.springframework.validation.Validator;

/**
 * 相関チェック（Day19）：パスワードと確認用パスワードが一致すること。
 * 1つの項目だけでは判断できないチェックなので、Bean Validation ではなく Spring の Validator で書く。
 */
@Component
public class AccountCreateFormValidator implements Validator {

    @Override
    public boolean supports(Class<?> clazz) {
        return AccountCreateForm.class.isAssignableFrom(clazz);
    }

    @Override
    public void validate(Object target, Errors errors) {
        // 単項目チェックでエラーになっている項目は、相関チェックをしない
        if (errors.hasFieldErrors("password") || errors.hasFieldErrors("confirmPassword")) {
            return;
        }
        AccountCreateForm form = (AccountCreateForm) target;
        if (!form.getPassword().equals(form.getConfirmPassword())) {
            errors.rejectValue("confirmPassword", "e.td.account.8002");
        }
    }
}
