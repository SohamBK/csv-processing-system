import UploadForm from "./components/UploadForm";
import JobList from "./components/JobList";

function App() {
  return (
    <div className="min-h-screen bg-gray-100 p-6">
      <div className="max-w-xl mx-auto">
        <h1 className="text-2xl font-bold mb-4">CSV Processor</h1>
        <UploadForm />
        <JobList />
      </div>
    </div>
  );
}

export default App;
