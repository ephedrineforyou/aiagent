from functions.get_files_info import get_files_info

test = get_files_info("calculator", ".")
print(test)

test = get_files_info("calculator", "pkg")
print(test)

test = get_files_info("calculator", "/bin")
print(test)

test = get_files_info("calculator", "../")
print(test)
