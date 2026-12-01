package com.example.todo.app.account;

import org.springframework.security.core.annotation.AuthenticationPrincipal;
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

import com.example.todo.domain.model.Account;
import com.example.todo.domain.service.account.AccountService;
import com.example.todo.domain.service.userdetails.AccountUserDetails;

@Controller
@RequestMapping("account")
public class AccountController {

    private final AccountService accountService;

    private final AccountCreateFormValidator accountCreateFormValidator;

    public AccountController(AccountService accountService,
            AccountCreateFormValidator accountCreateFormValidator) {
        this.accountService = accountService;
        this.accountCreateFormValidator = accountCreateFormValidator;
    }

    /** accountCreateForm の入力チェックに、相関チェックの Validator を追加する（Day19）。 */
    @InitBinder("accountCreateForm")
    public void initBinder(WebDataBinder binder) {
        binder.addValidators(accountCreateFormValidator);
    }

    /** ログイン中のアカウントの情報を表示する（セキュリティチュートリアルと同じ）。 */
    @GetMapping
    public String view(@AuthenticationPrincipal AccountUserDetails userDetails, Model model) {
        Account account = userDetails.getAccount();
        model.addAttribute(account);
        return "account/view";
    }

    /** Day19：アカウント登録画面を表示する。 */
    @GetMapping("createForm")
    public String createForm(AccountCreateForm accountCreateForm) {
        return "account/createForm";
    }

    /** Day19：アカウントを登録する。 */
    @PostMapping("create")
    public String create(@Validated AccountCreateForm accountCreateForm, BindingResult bindingResult,
            Model model, RedirectAttributes attributes) {
        if (bindingResult.hasErrors()) {
            return "account/createForm";
        }

        Account account = new Account();
        account.setUsername(accountCreateForm.getUsername());
        account.setFirstName(accountCreateForm.getFirstName());
        account.setLastName(accountCreateForm.getLastName());
        try {
            accountService.create(account, accountCreateForm.getPassword());
        } catch (BusinessException e) {
            model.addAttribute(e.getResultMessages());
            return "account/createForm";
        }

        attributes.addFlashAttribute(ResultMessages.success().add("i.td.account.0001"));
        return "redirect:/login/loginForm";
    }
}
