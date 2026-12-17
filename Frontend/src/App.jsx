import { useState } from "react"

function App() {
  const [selectedFile,setSelectedFile] = useState(null)
  const [targetColumn,setTargetColumn] = useState("")
  const [result,setResult] = useState(null)
  const [error,setError] = useState('')
  const [loading,setLoading] = useState(false)
  
  function handleFileChange(event){
    const file = event.target.files[0]
    if (!file) return
    if (!file.name.toLowerCase().endsWith('.csv')){
      setError("Please select a csv file")
      setSelectedFile(null)
      return 
    }
    setError("")
    setResult(null)
    setSelectedFile(file)
  }
  async function handleSubmit(){
    if(!selectedFile){
      setError("Please Select a CSV file first")
      return
    }

    if(!targetColumn.trim()){
      setError("Please enter the target column name")
      return
    }

    const formData = new FormData()
    formData.append("file",selectedFile)
    formData.append("target_column",targetColumn.trim())

    try{
      setLoading(true)
      setError("")
      setResult(null)

      const response = await fetch(
        'http://127.0.0.1:8000/recommend',
        {
          method: 'POST',
          body: formData,
        }
      )
      const data = await response.json();

      if (!response.ok) {
        throw new Error(
        typeof data.detail === "string" ? data.detail: JSON.stringify(data.detail) || "Something went wrong"
        );
      }

      console.log("Backend Response:", data);
      setResult(data);
    }
    catch(err){
      setError(err.message || "Unable to connect to backend")
    }
    finally{
      setLoading(false)
    }
  }

    // Cross Validation Results
  const cvResults = result?.["cross validation"]?.results || {}
  const modelNames = Object.keys(cvResults)
  const metricNames = modelNames.length > 0
    ? Object.keys(cvResults[modelNames[0]])
    : []

  return (
    <div className="min-h-screen w-full bg-gray-100 flex">
      {/*Sidebar*/}
      <aside className="w-64 min-h-screen shrink-0 bg-slate-900 text-white p-6 hidden md:block">
        <h1 className="text-2xl font-bold mb-10">
          Model Recommender
          <span className="text-blue-400">.</span>
        </h1>

        <nav className="space-y-4">
          <div className="bg-blue-600 p-3 rounded-lg">Dashboard</div>
          <div className="p-3 text-gray-400">About Project</div>
        </nav>
      </aside>

      {/*Main content*/}
      <main className="flex-1 min-w-0 w-full p-5 md:p-8 lg:p-10 overflow-x-hidden">
        {/*header*/}
        <header className="mb-8">
          <h2 className="text-3xl font-bold text-gray-800">
            Dashboard
          </h2>
          <p className="text-gray-500 mt-2">Upload your dataset and find the best machine learning model</p>
        </header>

        {/*upload section*/}
        <section className="bg-white p-8 rounded-xl shadow-sm mb-8">
          <h3 className="text-xl font-semibold text-gray-800 mb-2">Upload Dataset</h3>
          <p className="text-gray-500 mb-6">Upload a CSV file to analyze and recommend the best model</p>

          <div className="border-2 border-dashed border-gray-300 rounded-xl p-10 text-center">
            <div className="text-4xl mb-4">📁</div>
              <p className="text-gray-700 font-medium">Select your CSV dataset</p>
            
            {/*CSV file input*/}
            <label className="inline-block bg-blue-600 hover:bg-blue-700 text-white px-6 py-3 rounded-lg cursor-pointer">
              Choose CSV File
                <input type="file"
                  accept = ".csv"
                  onChange={handleFileChange}
                  className="hidden"
                />
            </label>

            {/*Selected file*/} 
            {selectedFile && (<p className="text-green-600 mt-4">Selected File: {selectedFile.name}</p>)}

            {/*Error message*/}
            {error && (<p className="text-red-500 mt-4">{error}</p>)}

            <p className="text-gray-400 text-xs mt-4">Supported format: .csv</p>
          </div>

          {/*target column*/}
          <div className="mt-6">
            <label className="block text-gray-700 font-medium mb-2">Target Column</label>
            <input type = "text"
            value = {targetColumn}
            onChange={(e) => setTargetColumn(e.target.value)}
            placeholder="Example: HeartDisease"
            className="w-full border border-gray-300 rounded-lg p-3 outline-none focus:border-blue-500"/>

            <p className="text-gray-400 text-sm mt-2">Enter the column name you want to predict</p>
          </div>

          {/*Analyze button*/}
          <button 
            onClick={handleSubmit}
            disabled={loading}
            className="mt-6 bg-blue-600 hover:bg-blue-700 disabled:bg-blue-300 text-white px-8 py-3 rounded-lg"
          >
            {loading ? "Analyzing Dataset..." : "Analyze Dataset"}
          </button>
          {error && (
            <p className="text-red-500 mt-4">{error}</p>
          )}
        </section>

        {/* Backend Response */}
        {result && (
          <details className="bg-white rounded-xl shadow-sm mb-8">
            <summary className="p-5 font-semibold text-gray-800 cursor-pointer">
              View Complete Backend Response
            </summary>

            <div className="p-5 pt-0">
              <pre className="bg-gray-900 text-green-400 p-5 rounded-lg overflow-auto text-xs max-h-96">
                {JSON.stringify(result, null, 2)}
              </pre>
            </div>
          </details>
        )}

        {/*Data set overview */}
        <h3 className="text-xl font-semibold text-gray-800 mb-5">Dataset Overview</h3>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5 mb-8">
          <div className="bg-white p-6 rounded-xl shadow-sm">
            <p className="text-gray-500">Total Rows</p>
            <h2 className="text-3xl font-bold mt-2 text-gray-800">
              {result?.data_analysis?.["Total rows"] ?? "--"}</h2>
          </div>

          <div className="bg-white p-6 rounded-xl shadow-sm">
            <p className="text-gray-500">Total Columns</p>
            <h2 className="text-3xl font-bold mt-2 text-gray-800">
              {result?.data_analysis?.["Total columns"] ?? "--"}
            </h2>
          </div>

          <div className="bg-white p-6 rounded-xl shadow-sm">
            <p className="text-gray-500">Problem Type</p>
            <h2 className="text-2xl font-bold mt-2 text-gray-800">
              {result ? result["problem type"] : "--"}
            </h2>
          </div>
        </div>

        
        {/* Recommendation */}
        <section className="bg-white p-6 rounded-xl shadow-sm mb-8">

        <h3 className="text-xl font-semibold text-gray-800 mb-5">
          Best Model Recommendation
        </h3>

        {result ? (
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-5">

        {/* Best Model */}
        <div className="bg-blue-50 p-5 rounded-lg">
          <p className="text-gray-500">Best Model</p>
          <h2 className="text-2xl font-bold text-blue-600 mt-2">
            {result.recommendation.Best_Model}
          </h2>
        </div>

        {/* Selected Metric */}
        <div className="bg-gray-50 p-5 rounded-lg">
          <p className="text-gray-500">Evaluation Metric</p>
          <h2 className="text-xl font-bold text-gray-800 mt-2">
            {result.recommendation.Selected_metric}
          </h2>
        </div>

        {/* Best Score */}
        <div className="bg-green-50 p-5 rounded-lg">
          <p className="text-gray-500">Cross Validation Score</p>
          <h2 className="text-2xl font-bold text-green-600 mt-2">
            {(result.recommendation.Best_Score * 100).toFixed(2)}%
          </h2>
        </div>

      </div>
      ) : (
      <p className="text-gray-500">
        Your recommended machine learning model will appear here after dataset analysis.
      </p>
      )}
      </section>

      {/* Model Comparison Table */}
      <section className="bg-white p-6 rounded-xl shadow-sm mb-8">

        <h3 className="text-xl font-semibold text-gray-800 mb-5">
          Model Comparison
        </h3>

        {modelNames.length > 0 ? (
          <div className="w-full overflow-x-auto rounded-lg border border-gray-200">

           <table className="min-w-[1400px] w-full text-left border-collapse"> 

              <thead>
                <tr className="bg-gray-100">
                  <th className="p-4 text-gray-700">Model Name</th>

                  {metricNames.map((metric) => (
                    <th key={metric} className="p-4 text-gray-700">
                      {metric}
                    </th>
                  ))}
                </tr>
              </thead>

              <tbody>
                {modelNames.map((model) => (
                  <tr key={model} className="border-b border-gray-200">

                    <td className="p-4 font-medium text-gray-800">
                      {model}
                    </td>

                    {metricNames.map((metric) => (
                      <td key={metric} className="p-4 text-gray-600">
                        {typeof cvResults[model][metric] === "number"
                          ? cvResults[model][metric].toFixed(4)
                          : String(cvResults[model][metric])}
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>

            </table>

          </div>
        ) : (
          <p className="text-gray-500">
            Model comparison results will appear here after dataset analysis.
          </p>
        )}

      </section>

      </main>
    </div>
  )
}

export default App
