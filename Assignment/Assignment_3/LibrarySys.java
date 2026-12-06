public class LibrarySys {
  // (Put your Global Variables here)
  
  
  private BookDatabase bookDb;      // BookShelfDB object (DO NOT MODIFY)   
  
  //=============== Constructor =================
  public LibrarySys() {
    
  }
  
  //============= Private Methods ===============
  // (Put your Private methods here)
  
  
  //============= Public Methods ===============
  /* Import books from textfile to the BookDatabase object.
   * When importing, the program expects the data and format are all correct.
   * @param filename - The textfile containing all the book info.
   * @return         - The number of books added */
  public int ImportBooks(String filename) {
    return 0;   // Dummy return value
  }
  
  /* To add an individual book.
   * @param bookType    - The booktype that you are adding (refer back to the Book class for the value of each type
   * @param title       - The title of the book
   * @param numPages    - Number of pages for the book to be added
   * @param extraInfo   - Special information. Speciific to book type. Refer to
   *                      the Assignment PDF.
   * @return            - Returns 1 if the book is successfully added.
   *                      Returns 0 if the bookType value is incorrect.
   *                      Returns -1 if page number is invalid (Less than 1).
   *                      Returns -2 if ExtraInfo is invalid with the specified book type. 
   *                                 Refer to each book type's ExtraInfo to determine 
   *                                 what values are invalid. */
  public int AddBook(int bookType, String title, int numPages, String extraInfo) {
    return 0;   // Dummy return value
  }
  
  /* Displays all the books.
   * Note: This is the only except for you to print in the backend here */
  public void DisplayAllBooks() {
    
  }
  
  /* Displays all the books of the specified book type.
   * NOTE: This is the only except for you to print in the backend here.
   * @param bookType - The book type. Info can be found in
   *                   the Book class. */
  public void DisplayAllBooks(int bookType) {
    
  }
  
  /* Borrow a book from the library.
   * @param bookId   - The book to borrow
   * @param borrower - The borrower's name
   * @param numDays  - The days to borrow
   * @return         - Returns 1 if borrowing is succesful.
   *                   Returns -3 if the book ID doesn't exist in the system.
   *                   Returns -4 if the number of days doesn't satisfy the book borrowing rules. 
   *                   Returns -5 if someone else borrowed the book already. */
  public int BorrowBook(int bookId, String borrower, int numDays) {
    return 0;   // Dummy return value
  }
  
  /* Return a book to the library.
   * @param bookId  - The book to return
   * @return        - Returns 1 if returning is succesful.
   *                  Returns -3 if the book ID doesn't exist in the system.
   *                  Returns -6 if the book was never borrowed. */
  public int ReturnBook(int bookId) {
    return 0;   // Dummy return value
  }
}