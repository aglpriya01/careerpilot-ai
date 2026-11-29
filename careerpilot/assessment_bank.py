"""Multiple-choice question bank used by the skill assessment.

Each entry: (question, [options], correct_index, explanation)
Questions are ordered from easy to hard; the engine converts the score to a level 0-4.
"""

BANK = {
    "python": [
        ("What does `len([1, 2, 3][1:])` return?", ["3", "2", "1", "Error"], 1, "Slicing from index 1 gives [2, 3], whose length is 2."),
        ("Which structure gives the fastest average membership test (`x in coll`)?", ["list", "tuple", "set", "string"], 2, "Sets are hash-based, so lookups are O(1) on average."),
        ("What is the output of `def f(a, b=[]): b.append(a); return b` called as `f(1); f(2)` (second call)?", ["[2]", "[1, 2]", "[1]", "Error"], 1, "The default list is created once and shared between calls."),
    ],
    "javascript": [
        ("What does `typeof null` return?", ["'null'", "'undefined'", "'object'", "'number'"], 2, "A long-standing quirk: typeof null is 'object'."),
        ("Which keyword creates a block-scoped variable that can be reassigned?", ["var", "let", "const", "static"], 1, "`let` is block scoped and reassignable; `const` cannot be reassigned."),
        ("What is logged by `console.log(1); setTimeout(()=>console.log(2),0); Promise.resolve().then(()=>console.log(3));`?", ["1 2 3", "1 3 2", "3 1 2", "2 1 3"], 1, "Microtasks (promises) run before the timer callback."),
    ],
    "html_css": [
        ("Which HTML element is best for the main navigation links of a page?", ["<div>", "<nav>", "<section>", "<span>"], 1, "<nav> is the semantic element for navigation."),
        ("In the CSS box model, which property adds space INSIDE the border?", ["margin", "padding", "gap", "outline"], 1, "Padding is inside the border; margin is outside."),
        ("Which declaration centres a flex item both horizontally and vertically in its container?", ["align: center", "justify-content: center; align-items: center", "text-align: center", "float: center"], 1, "Use justify-content and align-items on the flex container."),
    ],
    "sql": [
        ("Which clause filters rows AFTER grouping?", ["WHERE", "HAVING", "ORDER BY", "LIMIT"], 1, "HAVING filters groups; WHERE filters rows before grouping."),
        ("What does a LEFT JOIN return?", ["Only matching rows", "All rows from the left table plus matches from the right", "All rows from both tables", "Rows not in the right table only"], 1, "Unmatched right-side columns are NULL."),
        ("Which index type/situation speeds up `WHERE email = 'x'` on a big table?", ["A composite index on unrelated columns", "An index on email", "Adding more SELECT columns", "Using DISTINCT"], 1, "An index on the filtered column avoids a full scan."),
    ],
    "git": [
        ("Which command records staged changes as a snapshot?", ["git push", "git commit", "git fetch", "git stash"], 1, "git commit saves staged changes into history."),
        ("What does `git merge` do?", ["Deletes a branch", "Combines another branch's history into the current branch", "Uploads commits to GitHub", "Reverts the last commit"], 1, "Merge integrates changes from another branch."),
        ("You committed a secret by mistake and pushed it. What is the right first step?", ["Delete the file in a new commit and move on", "Rotate the secret, then remove it from history", "Make the repo private only", "Rename the branch"], 1, "The secret remains in history, so rotate it first."),
    ],
    "dsa": [
        ("What is the time complexity of binary search on a sorted array?", ["O(n)", "O(log n)", "O(n log n)", "O(1)"], 1, "The search space halves every step."),
        ("Which data structure naturally supports 'undo' (last in, first out)?", ["Queue", "Stack", "Heap", "Hash map"], 1, "A stack is LIFO."),
        ("Detecting whether an array contains duplicates in O(n) time typically uses:", ["Nested loops", "Sorting only", "A hash set", "Binary search"], 2, "A set lets you check seen values in O(1)."),
    ],
    "math": [
        ("If A is a 2x3 matrix and B is 3x4, what is the shape of AB?", ["3x3", "2x4", "4x2", "Undefined"], 1, "(m x n)(n x p) = m x p."),
        ("The derivative of f(x) = x^2 is:", ["x", "2x", "x^2", "2"], 1, "Power rule: d/dx x^n = n x^(n-1)."),
        ("Gradient descent moves parameters in which direction?", ["Along the gradient", "Opposite to the gradient", "Perpendicular to it", "Randomly"], 1, "It steps against the gradient to reduce loss."),
    ],
    "stats": [
        ("The median is best described as:", ["The average", "The middle value of sorted data", "The most frequent value", "The range"], 1, "It is robust to outliers."),
        ("A 95% confidence interval means:", ["95% of data lies in it", "The method captures the true parameter in 95% of repeated samples", "The parameter is 95% likely in this interval", "p = 0.95"], 1, "It is a statement about the procedure over repeated sampling."),
        ("Which is the biggest risk of testing 20 hypotheses at p < 0.05 each?", ["Low power", "Inflated false positives", "Overfitting only", "No effect"], 1, "Multiple comparisons inflate the family-wise error rate."),
    ],
    "pandas": [
        ("Which Pandas call shows the count, mean and quartiles of numeric columns?", ["df.info()", "df.describe()", "df.head()", "df.shape"], 1, "describe() gives summary statistics."),
        ("How do you select rows where column 'age' > 18?", ["df[df['age'] > 18]", "df.filter('age' > 18)", "df.select(age > 18)", "df.where('age')"], 0, "Boolean masks index the DataFrame."),
        ("Which method counts missing values per column?", ["df.isna().sum()", "df.count_missing()", "df.null()", "df.dropna()"], 0, "isna() returns booleans; sum() counts them."),
    ],
    "ml": [
        ("Which is a supervised learning task?", ["Clustering customers", "Predicting house prices from labelled data", "Dimensionality reduction", "Anomaly discovery without labels"], 1, "Supervised learning uses labelled examples."),
        ("Why do we hold out a test set?", ["To speed up training", "To estimate performance on unseen data", "To increase accuracy", "To remove outliers"], 1, "It gives an unbiased estimate of generalisation."),
        ("A model has 99% training accuracy but 70% validation accuracy. This suggests:", ["Underfitting", "Overfitting", "Perfect fit", "Data leakage is impossible"], 1, "Large train/validation gap = overfitting."),
    ],
    "dl": [
        ("What does an activation function like ReLU provide?", ["Non-linearity", "Regularisation only", "Data cleaning", "Faster hardware"], 0, "Without non-linearity, stacked layers collapse into one linear map."),
        ("Backpropagation is used to:", ["Initialise weights", "Compute gradients of the loss for every weight", "Split the dataset", "Choose the architecture"], 1, "It applies the chain rule layer by layer."),
        ("Transfer learning means:", ["Training from scratch faster", "Reusing a pretrained model for a new task", "Moving data between GPUs", "Copying labels"], 1, "You fine-tune pretrained weights on your data."),
    ],
    "react": [
        ("In React, what triggers a re-render of a component?", ["Changing a local variable", "State or props changing", "Editing the CSS file", "Calling console.log"], 1, "State/prop updates schedule renders."),
        ("What is the purpose of the `key` prop in lists?", ["Styling", "Helping React identify items between renders", "Encrypting data", "Event handling"], 1, "Stable keys let React reconcile list items."),
        ("Which hook runs side effects such as data fetching after render?", ["useMemo", "useEffect", "useRef", "useId"], 1, "useEffect is for effects synchronised with rendering."),
    ],
    "apis": [
        ("Which HTTP method is normally used to create a new resource?", ["GET", "POST", "DELETE", "HEAD"], 1, "POST creates; GET reads."),
        ("What does HTTP status 404 mean?", ["Server error", "Resource not found", "Unauthorised", "Created"], 1, "404 = Not Found."),
        ("Which status best fits 'valid token but not allowed to access this resource'?", ["401", "403", "404", "500"], 1, "403 Forbidden; 401 is for missing/invalid authentication."),
    ],
    "linux": [
        ("Which command lists files with permissions and sizes?", ["ls -l", "cd -l", "cat -l", "pwd -l"], 0, "ls -l gives the long listing format."),
        ("What does `chmod 755 script.sh` do?", ["Deletes the script", "Sets rwx for owner and r-x for group/others", "Makes it read-only for everyone", "Changes owner"], 1, "7=rwx, 5=r-x."),
        ("What does `grep -r 'error' /var/log | wc -l` output?", ["A list of files", "The number of matching lines", "Disk usage", "Error codes"], 1, "grep finds matching lines; wc -l counts them."),
    ],
    "networking": [
        ("Which protocol translates domain names to IP addresses?", ["DHCP", "DNS", "ARP", "SMTP"], 1, "DNS resolves names."),
        ("HTTPS differs from HTTP mainly because it:", ["Is faster", "Encrypts traffic using TLS", "Uses UDP", "Needs no server"], 1, "TLS provides encryption and authentication."),
        ("Which layer of the OSI model does IP operate on?", ["Data link", "Network", "Transport", "Application"], 1, "IP is a Layer 3 (network) protocol."),
    ],
    "security": [
        ("Which attack inserts malicious SQL through user input?", ["XSS", "SQL injection", "CSRF", "Phishing"], 1, "Mitigate with parameterised queries."),
        ("Why should passwords be stored as salted hashes?", ["To compress them", "So a database leak does not reveal them", "To speed login", "To allow recovery"], 1, "Salted slow hashes resist cracking."),
        ("The principle of least privilege says:", ["Everyone is admin", "Give only the access needed to do the job", "Disable logging", "Share one account"], 1, "It limits the blast radius of compromise."),
    ],
    "docker": [
        ("A Docker image is:", ["A running process", "A read-only template for creating containers", "A virtual machine", "A network"], 1, "Containers are running instances of images."),
        ("Which file defines how to build an image?", ["docker-compose.yml", "Dockerfile", "package.json", ".env"], 1, "The Dockerfile contains build instructions."),
        ("How do containers differ from VMs?", ["They include a full guest OS", "They share the host kernel", "They need a hypervisor", "They cannot be isolated"], 1, "Containers share the host kernel and are lightweight."),
    ],
}
