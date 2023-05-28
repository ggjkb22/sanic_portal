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
    console.log("ok");
};

$().ready(function () {
    var icon = "<i class='fa fa-times-circle'></i> ";
    $("#authSettingsForm").submit(function(e){
        e.preventDefault();  
        $.ajax({
            type: $(this).attr('method'),
            url: $(this).attr('action'),
            data: $(this).serialize(),
            success: function(response) {
              console.log('认证配置更新成功: ', response);
            },
            error: function(xhr, status, error) {
              console.error('表单提交失败: ', error);
            }
          });
        refreshTab();
    });
});
