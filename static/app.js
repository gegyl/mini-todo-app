//这三行的意思是先找到页面上的元素
const todoInput = document.getElementById("todoInput");
const addBtn = document.getElementById("addBtn");
const todoList = document.getElementById("todoList");

//先定义一个函数，名字叫renderTodos,它接收一个参数todos，这个函数的作用就是“把待办数据显示到页面上”
function renderTodos(todos) {
    //先把列表区域清空，每次重新渲染时，如果不清空旧内容，新的再加上去就会重复
  todoList.innerHTML = "";
//把todos数组里的每一条代办，都拿出来处理一次,forEach就是逐个遍历的意思
  todos.forEach(todo => {
    //在js里新建一个<li>元素，ul是整个列表容器，li是列表里的某一项
    const li = document.createElement("li");

    //innerHTMl的意思是指给新建的li塞进内容
    //内容1显示这条待办的文字内容
    //内容2就是给这条待办配一个Delete按钮
    li.innerHTML = `
      <span>${todo.text}</span>
      <button class="delete-btn" onclick="deleteTodo(${todo.id})">Delete</button>
    `;
//把刚造好的这个li，放进todoList这个列表容器里
//appendChild()是JavaScript中的一个DOM方法，用于将一个新节点插入到指定父节点的子节点列表的末尾
    todoList.appendChild(li);
  });
}

//去获取所有待办，这个函数里会有等待后端返回结果的异步操作
//因为网络请求不是瞬间完成的，浏览器要等后端回应，所以这里用async
async function fetchTodos() {
    //向后端的/todos路径发一个请求，因为没写method，所以默认就是GET /todos 
  const response = await fetch("/todos");
  //把后端返回的内容，解析成 JavaScript 能用的数据
  const todos = await response.json();
  //把刚刚拿到的待办数据，显示到页面上，render通常是指将数据模型转换为DOM元素并插入到文档中的过程
  renderTodos(todos);
}

//点击add按钮之后要执行的事情
async function addTodo() {
    //从输入框拿到用户输入的文字
  const text = todoInput.value.trim();

  //如果输入框是空的，就弹个提示，并停止执行
  //！text：如果是空字符串时就会成立，alert时一个浏览器提示框
  //return表示到这里就结束了，不再往下执行了
  if (!text) {
    alert("Please enter a todo");
    return;
  }

  //真正向后端提交的新待办
  //请求发给后端的路径/todos，fetch 是一个原生的浏览器内置 API（函数）
  //能以更简洁、可读的方式发送 GET/POST 等 HTTP 请求并处理响应。
  const response = await fetch("/todos", {
    //post是提交数据的意思
    method: "POST",
    //告诉后端我发过去的数据格式是JSON
    headers: {
      "Content-Type": "application/json"
    },
    //把{{text}}这个JS对象，转换成JSON字符串，再发给后端
    body: JSON.stringify({ text })
  });
//判断是否成功,response.ok一般对应HTTP 200～299这种成功状态
  if (response.ok) {
    todoInput.value = ""; //当你点击Add后，输入框会清空
    fetchTodos(); //再去后端请求一次全部待办
  } else {
    //如果后端返回失败，就把错误信息拿出来，弹给用户看
    const errorData = await response.json();
    alert(errorData.detail || "Failed to add todo");
  }
}
//它需要知道要删哪一条，所以接收一个 todoId，比如deleteTodo(1)
async function deleteTodo(todoId) {
    //fetch可以将网络请求发送到服务器，并在需要时加载新信息。 
  const response = await fetch(`/todos/${todoId}`, {
    method: "DELETE"
  });

  if (response.ok) {
    fetchTodos();
  } else {
    alert("Failed to delete todo");
  }
}

//当addBtn这个按钮被点击时，就执行addTodo
addBtn.addEventListener("click", addTodo);


//当页面一打开就先加载一次数据
fetchTodos();