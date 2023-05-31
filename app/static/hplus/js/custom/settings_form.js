// 刷新当前标签页
function refreshTab() {
    var a = window.parent.document.querySelector('.page-tabs-content');
    var currentId = $(a).find('.active').attr('data-id');
    var target = window.parent.document.querySelector('.J_iframe[data-id="' + currentId + '"]');
    var url = $(target).attr('src');
    $(target).attr('src', url).ready();
};

// 关闭当前标签页
function tabCloseCurrent() {
    var a = window.parent.document.querySelector(".page-tabs-content .active i");
    $(a).click();
};

$().ready(function () {
    var icon = "<i class='fa fa-times-circle'></i> ";
    $("#authSettingsForm").submit(function (e) {
        e.preventDefault();
        $(".help-block.m-b-none.auth-settings").remove();
        $("div.form-group").removeClass("has-error");
        $.ajax({
            type: $(this).attr('method'),
            url: $(this).attr('action'),
            data: $(this).serialize(),
            success: function (res) {
                var code = res.status_code;
                if (code === 200) {
                    window.parent.toastr.success(res.message);
                    refreshTab();
                } else if (code === 406){
                    for (var key in res.errors) {
                        var err_msg = '<span class="help-block m-b-none auth-settings" style="text-align: left; float: left; color: red;"><i class="fa fa-times-circle"></i>' + "&nbsp;" + res.errors[key] + '</span>';
                        var jq_dom = $("[name=" + key + "]");
                        jq_dom.closest("div.form-group").addClass("has-error");
                        jq_dom.after(err_msg);
                    }
                } else if (code === 403) {
                    window.parent.toastr.warning(res.message)
                } else {
                    setTimeout(function(){
                        if (res.url != null) {
                            window.parent.location.href = res.url;
                        };
                    }, 3000);
                    window.parent.toastr.error(res.message || "未指定的错误！");
                };
            },
            error: function(xhr, status, error) {
                window.parent.toastr.error("服务器内部错误!");
            }
        });
    });
});
