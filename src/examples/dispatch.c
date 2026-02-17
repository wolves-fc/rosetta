#include <stdio.h>

#include "rosetta/rosetta.h"

int main(int argc, char **argv)
{
	if (argc < 2)
	{
		fprintf(stderr,
				"usage: %s '{\"project\":\"alpha\",\"version\":\"1.1.0\",\"action\":\"upper\",\"args\":\"hi\"}'\n",
				argv[0]);
		return 2;
	}
	RosettaStatus s = rosetta_translate(argv[1], "projects");
	if (s != ROSETTA_OK)
	{
		return (int)s;
	}
	return 0;
}
