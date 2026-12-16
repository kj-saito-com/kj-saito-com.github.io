package com.example.todo.app.account;

import java.io.Serializable;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Pattern;
import jakarta.validation.constraints.Size;

/**
 * アカウント登録画面の入力値（Day19）。
 * 入力チェックは、ハッシュ化する前の平文のパスワードに対して行う。
 */
public class AccountCreateForm implements Serializable {

    private static final long serialVersionUID = 1L;

    @NotBlank
    @Size(min = 4, max = 128)
    @Pattern(regexp = "^[a-zA-Z0-9_]*$")
    private String username;

    /** 上限の128文字は、極端に長い入力でハッシュ化に時間がかかるのを防ぐため。 */
    @NotBlank
    @Size(min = 8, max = 128)
    private String password;

    @NotBlank
    private String confirmPassword;

    @NotBlank
    @Size(max = 128)
    private String firstName;

    @NotBlank
    @Size(max = 128)
    private String lastName;

    public String getUsername() {
        return username;
    }

    public void setUsername(String username) {
        this.username = username;
    }

    public String getPassword() {
        return password;
    }

    public void setPassword(String password) {
        this.password = password;
    }

    public String getConfirmPassword() {
        return confirmPassword;
    }

    public void setConfirmPassword(String confirmPassword) {
        this.confirmPassword = confirmPassword;
    }

    public String getFirstName() {
        return firstName;
    }

    public void setFirstName(String firstName) {
        this.firstName = firstName;
    }

    public String getLastName() {
        return lastName;
    }

    public void setLastName(String lastName) {
        this.lastName = lastName;
    }
}
