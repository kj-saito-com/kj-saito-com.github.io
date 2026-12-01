package com.example.todo.app.account;

import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.validation.BindingResult;
import org.springframework.validation.annotation.Validated;
import org.springframework.web.bind.WebDataBinder;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.InitBinder;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.servlet.mvc.support.RedirectAttributes;
import org.terasoluna.gfw.common.exception.BusinessException;
import org.terasoluna.gfw.common.message.ResultMessages;

import com.example.todo.domain.service.account.AccountService;

@Controller
@RequestMapping("account")
public class AccountController {

    private final AccountService accountService;

    private final AccountFormValidator accountFormValidator;

    public AccountController(AccountService accountService,
            AccountFormValidator accountFormValidator) {
        this.accountService = accountService;
        this.accountFormValidator = accountFormValidator;
    }

    /** accountForm の入力チェックに、相関チェックの Validator を追加する。 */
    @InitBinder("accountForm")
    public void initBinder(WebDataBinder binder) {
        binder.addValidators(accountFormValidator);
    }

    @GetMapping("register")
    public String registerForm(AccountForm accountForm) {
        return "account/registerForm";
    }

    @PostMapping("register")
    public String register(@Validated AccountForm accountForm, BindingResult bindingResult,
            Model model, RedirectAttributes redirectAttributes) {
        if (bindingResult.hasErrors()) {
            return "account/registerForm";
        }
        try {
            accountService.register(accountForm.getUsername(), accountForm.getPassword());
        } catch (BusinessException e) {
            model.addAttribute(e.getResultMessages());
            return "account/registerForm";
        }
        redirectAttributes.addFlashAttribute(ResultMessages.success().add("i.td.account.0001"));
        return "redirect:/login";
    }
}
