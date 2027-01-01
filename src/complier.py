from nodes_edge import graph



query = input("enter query :")
response = graph.invoke({"query":query})
print(response['summary'])