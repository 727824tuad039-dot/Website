import { useState } from "react";

function App() {
  let [count, setCount] = useState(0);
  let [name, setName] = useState("");
  let [submittedName, setSubmittedName] = useState("");

  const handleIncrement = () => {
    setCount((currentCount) => currentCount + 1);
  };
  const handleNameChange = (event) => {
    setName(event.target.value);
  };
  const handleSubmit = (event) => {
    event.preventDefault();
    setSubmittedName(name);
  };

  return (
    <div className="App">
      <h1>Count: {count}</h1>
      <button onClick={handleIncrement}>Increment</button>
      <form onSubmit={handleSubmit} style={{ marginTop: "20px" }}>
        <label htmlFor="name">Name:</label>
        <input
          id="name"
          type="text"
          value={name}
          onChange={handleNameChange}
        />
        <button type="submit">Submit</button>
      </form>
      {submittedName && <p>Hello, {submittedName}!</p>}
    </div>
  );
}

export default App;




















