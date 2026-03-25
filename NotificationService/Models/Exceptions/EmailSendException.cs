namespace Models.Exceptions;

public class EmailSendException(string message, Exception innerException) : Exception(message, innerException)
{
}

